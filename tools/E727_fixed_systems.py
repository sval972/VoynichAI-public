from src.statistics.lexical_junction import System,Rule

def systems():
    return [
      System((0,1),[(0,),(0,0),(1,)]),
      System((0,1),[(0,),(0,0),(1,)],[Rule('FUSE','JOIN',(),(0,),(0,),(1,))]),
      System((0,1),[(0,),(1,),(0,1)],[Rule('PREFIX','JOIN',(),(0,),(1,),(0,))]),
      System((0,1),[(0,1),(1,0)],[Rule('CONTEXT','JOIN',(0,),(1,),(1,),(0,))]),
      System((0,1),[(0,),(1,)],[Rule('DELETE','FINAL',(),(0,),(),())]),
      System((0,1),[(0,),(1,)],[Rule('A','JOIN',(),(0,),(1,),(0,)),Rule('B','JOIN',(),(0,),(1,),(1,))]),
    ]
