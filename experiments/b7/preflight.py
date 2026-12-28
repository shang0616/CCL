"""Development-only oracle. No predicted address or comparison result goes to the run."""
from workload import (T, V, BUILD, APP, FULL, words, sources, variants, verifier,
                      require, bind, link, direct, RET)
from collections import Counter
from experiments.b2d import oracle
from experiments.b4.review import source_result, classify


def simulate():
    t,v=words(T),words(V)
    def run(src,data,budget):
        body=oracle.assemble(src)
        require(body and oracle.legal(body,8),'bad program')
        require(len(data)<=600,'data limit')
        result=oracle.replay(body,data,8,*budget)[0]
        require(result==source_result(src,data,*budget),'source/image mismatch')
        return result

    sizes={}
    def generate(key,s):
        response=run(t,s,BUILD)
        product=oracle.assemble(s)
        require(response[0]==0 and response[4:]==product,'T build',key,response[:4])
        sizes[key]=1+len(s)+len(product)
        return product

    generate('T',t)
    generate('V',v)
    require(sizes['T']==861 and sizes['V']>600,'boundary')
    seed=run(v,verifier(RET,[4,1,0,0]),[FULL,1,0])
    require(seed[0]==0 and seed[4:]==[1],'seed')
    answers={}
    jobs=['seed/T','seed/V','seed/check']
    counts=Counter()
    for group,(s,data) in sources().items():
        image=generate(group,s)
        jobs.append('build/'+group)
        for variant,src,img,xs,fuel in variants(group,s,image,data):
            name='case/'+group+'/'+variant
            require(oracle.legal(img,8),name,'structural')
            correct=oracle.assemble(src)==img
            ref=classify(direct(src,img,xs,APP))
            require((ref[0]!=9)==correct,name,'B4')
            receipt=run(v,verifier(src,img),[fuel,1,0])
            ticket=bind(src,img,xs,fuel)
            verdict=link(ticket,True,ticket,receipt)
            expected='unresolved' if fuel==1 else ('grant' if correct else 'reject')
            require(verdict==expected,name,receipt,expected)
            counts[verdict]+=1
            jobs.append(name+'/V')
            if verdict=='grant':
                jobs.append(name+'/app')
                require(ref==run(src,xs,APP),name,'effects')
            jobs.append(name+'/B4')
            # Offline intervention only. Never run a rejected image through S0.
            answers[name]=dict(verdict=verdict,validator=receipt,direct=ref,
                               unchecked=oracle.replay(img,xs,8,*APP)[0])
    def result(k): return answers['case/'+k]
    require(result('events/base')['direct'][4:]==[1,1,2,1,1,0,1],'events')
    require(result('memory/base')['direct'][4:]==[6] and result('memory/overflow')['direct'][0]==4,'memory')
    require(result('branch/taken')['unchecked'][4:]==[0] and result('branch/base')['direct'][4:]==[] and
            result('branch/visible')['direct']==result('branch/hidden')['unchecked'] and
            result('branch/visible')['direct'][4:]==[7],'branch')
    require(counts==dict(grant=10,reject=18,unresolved=2) and len(jobs)==len(set(jobs))==77,
            'coverage',counts,len(jobs))
    require(sizes['edge']==597,'size')
    return dict(jobs=jobs,counts=dict(counts),answers=answers,widths=sizes)
