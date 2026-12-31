"""External finite check before building. Missing values range over the entire domain."""
import json
from itertools import product

def check():
    digits = list(range(10))
    partial = [None, *digits]
    def possibilities(a,b):
        x = digits if a is None else [a]
        y = digits if b is None else [b]
        return {i*j for i,j in product(x,y)}
    visible = unique = extra = unsafe = 0
    for a,b in product(partial,repeat=2):
        answers = possibilities(a,b)
        visible += 1
        unique += len(answers)==1
        fixed = a is not None and b is not None
        extra += len(answers)==1 and not fixed
        unsafe += 0 in answers and len(answers)>1
        short = a==0 or b==0
        if (short or fixed) != (len(answers)==1) or (short and answers!={0}):
            raise ValueError("no exact short proof")
    if extra!=2 or unsafe==0:
        raise ValueError("unhelpful environment")
    return dict(partial=visible,unique=unique,all_operands=100,additional=extra,
                possible_false_zero=unsafe,missing_times_three=sorted(possibilities(None,3)),
                missing_times_zero=sorted(possibilities(None,0)))

if __name__ == "__main__":
    print(json.dumps(check(),indent=2))
