"""Finite coordinate-code comparator and an explicitly reconstructed table-and-grille."""
from itertools import product
from random import Random

from src.statistics.campaign_generators import normalized_words
from src.statistics.naibbe_table_audit import ACTIVE


class CoordinateCode:
    """Polybius X.45–46 coordinate principle transported to the 23-letter normalized input."""
    digits = "oqedy"

    def __init__(self, shuffle_seed=None):
        letters=list(ACTIVE)
        if shuffle_seed is not None:
            Random(shuffle_seed).shuffle(letters)
        pairs = (x+y for x,y in product(self.digits,repeat=2))
        self.codes=dict(zip(letters,pairs))
        self.reverse={v:k for k,v in self.codes.items()}
        if len(self.reverse)!=len(letters):
            raise ValueError("Codeword collision")

    def line(self,text):
        return ["".join(self.codes[c] for c in word) for word in normalized_words(text)]

    def decode(self,token):
        if not token or len(token)%2:
            raise ValueError("Incomplete coordinate pair")
        try:
            return "".join(self.reverse[token[i:i+2]] for i in range(0,len(token),2))
        except KeyError as error:
            raise ValueError("Unused coordinate") from error


class Grille:
    """Independent reconstruction. No source text, native word counts or upstream program."""
    # A finite experimenter-specified stock. Multiplicity gives cell-draw probability.
    stocks=(("","", "q","qo","o","ch","sh","d","t","k"),
            ("","","a","o","e","ee","i","ol","ar","al"),
            ("","","y","dy","n","in","iin","r","l","s"))
    heights=(0,1,-1)
    bands=12

    def __init__(self,seed):
        self.rng=Random(seed)
        self.new_page()

    def new_page(self):
        self.cells=[[[self.rng.choice(stock) for stock in self.stocks] for _ in range(self.bands)]
                    for _ in range(40)]
        self.row=self.band=0
        self.line_start=0

    def draw(self):
        for _ in range(500):
            word="".join(self.cells[(self.row+dh)%40][self.band][j] for j,dh in enumerate(self.heights))
            self.row=(self.row+self.rng.choice((-2,-1,0,1,2)))%40
            self.band=(self.band+1)%self.bands
            if word:
                return word
        raise RuntimeError("No nonempty cell combination after 500 placements")

    def end_line(self):
        self.line_start=(self.line_start+1)%40
        self.row,self.band=self.line_start,0

    def line(self,width=55):
        words=[]
        chars=0
        while chars<width:
            word=self.draw()
            words.append(word)
            chars+=len(word)+(len(words)>1)
        self.end_line()
        return words
