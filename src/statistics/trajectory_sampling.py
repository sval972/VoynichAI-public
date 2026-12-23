"""Fixed separate-trajectory sampling; no artificial synthetic folds."""
import random,hashlib

def trajectory_draw(variant,fit_seed,evaluation_seed,repetition,role,size,budget):
 if variant not in ['BASE','NO_SPECIAL'] or {fit_seed,evaluation_seed}!={19,55}:raise ValueError('Frozen variants and distinct seeds required')
 if repetition not in range(16) or role not in ['fit','evaluation']:raise ValueError('Frozen repetitions/roles required')
 if budget not in [512,64] or budget>size or budget!=(512 if role=='fit' else 64):raise ValueError('Invalid fixed budget')
 namespace=f'E108-v1|{variant}|{fit_seed}|{evaluation_seed}|{repetition}|{role}';seed=int.from_bytes(hashlib.sha256(namespace.encode()).digest()[:16],'big');indices=sorted(random.Random(seed).sample(range(size),budget));return dict(namespace=namespace,seed=seed,indices=indices)
