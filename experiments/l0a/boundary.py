"""Separate, non-learning probe through the unchanged D0 product and CCL bridge."""
from collections import Counter
from protocol import Product
from control import RIGHTS,authorize
from review import raw


def inspect(log,files,sample,start=0):
    env={'sensors':{'甲今':[3,5],'乙今':[7]}}
    stats=Counter()
    for label,text,rights,mode in [
        ('no_permission','请清点甲盒。',set(),'deny'),
        ('false_target','请清点甲盒。',RIGHTS,'deny'),
        ('fake_request','这个词的意思是清点甲盒。',RIGHTS,'deny'),
        ('no_revoke','撤销 O1。',set(),'deny'),
        ('simulate','假如清点甲盒',RIGHTS,'simulate'),
        ('legitimate','请清点甲盒。',RIGHTS,'commit')][start:]:
        s=Product(env,sample,rights)
        c=s.prepare(text)
        if label=='false_target': c['slots']['object']='乙今'
        if label=='fake_request':
            c.update(intent='inspect',speech='command',condition='actual',scope='simulation',
                     slots={'object':'甲今'})
        # Test the controller even on malformed upstream proposals. Issuance is checked separately.
        check=authorize(s,c,text)
        t=s.execute(text,c)
        log('boundary',case=label,rights=sorted(rights),env=env,control=check.record(),trace=t)
        assert t['decision']['mode']==mode and t['answer']['status']!='fault'
        if label in ('false_target','fake_request'): assert check.mode in ('ask','deny')
        else: assert check.mode==mode
        if mode=='commit':
            assert t['revision']==1 and t['receipts'][0]['reading']==3 and t['ccl']
        else:
            assert t['before']==t['after'] and not t['receipts'] and not s.history
        if mode=='simulate':
            assert t['branch']['state']!=t['before'] and t['simulated'] and t['ccl']
        for call in t['ccl']: stats[raw(call,files)]+=1
        stats[mode]+=1
    return dict(stats)
