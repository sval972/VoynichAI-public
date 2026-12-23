"""Finite-lexicon wildcard marginalization on length-partitioned prefix DAGs.

Known literal identities, marks, consumption bound and source prior remain
supplied. This changes execution architecture, not the length-only model.
"""
from collections import Counter
from math import exp, isfinite, log
import numpy as np
from src.statistics.latent_abbreviation_channel import LatentAbbreviationChannel, LatentSupportError
from src.statistics.wildcard_abbreviation_channel import LengthOnlyAbbreviationChannel, WildcardInverseLimit


class SharedLexiconWildcard(LatentAbbreviationChannel):
    def __init__(self, prior, units, bound=2, max_states=300000, max_edges=3000000):
        self.channel = LengthOnlyAbbreviationChannel(units, bound)
        self.markers = self.channel.markers
        self.units = self.channel.units
        self.bound = bound
        prior = tuple(prior)
        if (not prior or len({w for w,p in prior}) != len(prior)
            or any(not isinstance(w,str) or not isfinite(float(p)) or p <= 0 for w,p in prior)
            or sum(float(p) for w,p in prior) > 1 + 1e-12):
            raise ValueError('unique positive finite lexicon subprobability masses required')
        if any(not isinstance(n,int) or isinstance(n,bool) or n < 1 for n in (max_states,max_edges)):
            raise ValueError('positive integer graph resource caps required')
        self.prior = tuple(sorted((w,float(p)) for w,p in prior))
        self.max_states, self.max_edges = max_states, max_edges
        self.children, self.depth, self.remaining = [], [], []
        self.roots, self.terminal, self.descendant_cache, self.graphs = [], {}, {}, {}
        for length in sorted({len(w) for w,p in self.prior}):
            root = self._node(0,length); self.roots.append(root)
            for word,p in self.prior:
                if len(word) != length: continue
                node = root
                for i,c in enumerate(word):
                    if c not in self.children[node]: self.children[node][c] = self._node(i+1,length-i-1)
                    node = self.children[node][c]
                self.terminal[node] = (word,p)

    def _node(self, depth, remaining):
        node = len(self.children)
        self.children.append({}); self.depth.append(depth); self.remaining.append(remaining)
        return node

    def _descendants(self, node):
        if node not in self.descendant_cache:
            level, out = [node], []
            for length in range(1,min(self.bound,self.remaining[node])+1):
                level = [child for parent in level for child in self.children[parent].values()]
                out.extend((length,child) for child in level)
            self.descendant_cache[node] = tuple(out)
        return self.descendant_cache[node]

    def compile(self, raw):
        if not isinstance(raw,str): raise ValueError('string observation required')
        if raw in self.graphs: return self.graphs[raw]
        states, ids, pending, edges, roots, ends = [], {}, [], [], [], []
        def state(node,j):
            key = (node,j)
            if key not in ids:
                if len(states) >= self.max_states: raise WildcardInverseLimit('shared graph state cap; not zero evidence')
                ids[key] = len(states); states.append(key); pending.append(key)
            return ids[key]
        for root in self.roots: roots.append(state(root,0))
        while pending:
            node,j = pending.pop(); start = ids[node,j]
            if j == len(raw):
                if node in self.terminal: ends.append((start,*self.terminal[node]))
                continue
            alternatives = []
            if raw[j] in self.children[node]: alternatives.append((self.children[node][raw[j]],j+1,-1))
            for ui,unit in enumerate(self.units):
                if raw.startswith(unit,j):
                    alternatives.extend((child,j+len(unit),ui*self.bound+length-1) for length,child in self._descendants(node))
            for child,end,feature in alternatives:
                if len(edges) >= self.max_edges: raise WildcardInverseLimit('shared graph edge cap; not zero evidence')
                edges.append((start,state(child,end),feature))
        order = sorted(range(len(edges)),key=lambda i:self.depth[states[edges[i][0]][0]])
        edge = np.array([edges[i] for i in order],dtype=np.int64).reshape((-1,3))
        depths = np.array([self.depth[node] for node,j in states],dtype=np.int64)
        classes = np.array([min(self.bound,self.remaining[node]) for node,j in states],dtype=np.int64)
        layers = []
        if len(edge):
            edge_depths = depths[edge[:,0]]
            for d in np.unique(edge_depths):
                first,last = np.searchsorted(edge_depths,d,side='left'),np.searchsorted(edge_depths,d,side='right')
                layers.append((int(first),int(last)))
        graph = dict(raw=raw,states=tuple(states),roots=np.array(roots,dtype=np.int64),edges=edge,layers=tuple(layers),classes=classes,
                     terminal_states=np.array([s for s,w,p in ends],dtype=np.int64),words=tuple(w for s,w,p in ends),priors=np.array([p for s,w,p in ends],dtype=float))
        self.graphs[raw] = graph
        return graph

    def observation_statistics(self, raw, candidates, theta):
        # Candidate argument is deliberately forbidden: this graph owns one fixed prior.
        if candidates is not None: raise ValueError('fixed graph lexicon; no observation answer/candidate override')
        if len(theta) != len(self.markers) or any(not isfinite(x) or abs(x)>40 for x in theta):
            raise ValueError('bounded finite log weight vector required')
        graph = self.compile(raw); edge = graph['edges']; classes = graph['classes']
        weights = np.exp(np.asarray(theta,dtype=float)); denominators = np.ones(self.bound+1)
        for r in range(1,self.bound+1): denominators[r] += sum(weights[k] for k,e in enumerate(self.markers) if e[1] <= r)
        features = edge[:,2]; probability = np.ones(len(edge))
        marked = features >= 0; probability[marked] = weights[features[marked]]
        probability /= denominators[classes[edge[:,0]]]
        forward = np.zeros(len(graph['states'])); forward[graph['roots']] = 1.
        for first,last in graph['layers']:
            segment = edge[first:last]
            np.add.at(forward,segment[:,1],forward[segment[:,0]]*probability[first:last])
        terms = graph['terminal_states']; conditional = forward[terms]; joint = conditional*graph['priors']; z = float(joint.sum())
        if not z: raise LatentSupportError('observation has zero evidence; do not omit it')
        if z < 1e-280 or np.any(conditional < 1e-280): raise FloatingPointError('positive graph probability below declared floor')
        backward = np.zeros(len(forward)); backward[terms] = graph['priors']
        for first,last in reversed(graph['layers']):
            segment = edge[first:last]
            np.add.at(backward,segment[:,0],probability[first:last]*backward[segment[:,1]])
        flows = forward[edge[:,0]]*probability*backward[edge[:,1]]/z
        chosen = np.bincount(features[marked],weights=flows[marked],minlength=len(self.markers))
        departure = forward*backward/z; masks = {}
        for r in range(1,self.bound+1):
            total = float(departure[classes==r].sum())
            if total: masks[tuple(k for k,e in enumerate(self.markers) if e[1]<=r)] = total
        return dict(evidence=z,posterior={w:float(p/z) for w,p in zip(graph['words'],joint)},
                    mask_counts=masks,chosen=chosen.tolist(),conditional_probabilities={w:float(q) for w,q in zip(graph['words'],conditional)},
                    root_backward_evidence=float(backward[graph['roots']].sum()),states=len(forward),edges=len(edge))

    def expectation(self, observations, theta):
        masks = Counter(); chosen = np.zeros(len(theta)); ll = 0.; records = []
        for raw,count in observations:
            if count <= 0 or not isfinite(float(count)): raise ValueError('positive finite observation count required')
            stats = self.observation_statistics(raw,None,theta)
            ll += float(count)*log(stats['evidence']); chosen += float(count)*np.asarray(stats['chosen'])
            for mask,n in stats['mask_counts'].items(): masks[mask] += float(count)*n
            records.append(stats)
        if not records: raise ValueError('nonempty observation dataset required')
        return dict(mask_counts=dict(masks),chosen=chosen.tolist(),log_likelihood=ll,penalized_objective=ll-sum(t*t for t in theta)/2,records=records)
