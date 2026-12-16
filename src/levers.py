"""Python reference for the policy levers ($ per worker per year). Used by tests/check_model.py."""
from model import evaluate, base_params

def crf(rate, L): return rate/(1-(1+rate)**-L)
def sff(rate, L): return rate/((1+rate)**L-1)
def lev(r, view='Measurable only', tax=0, reimb=0, grant=0, cut=0, buy=0, liab=0, pen=0, prog=0, ci='No'):
    N, p, d = r['N'], r['p_event'], r['disc']
    out = {}
    for s in ('n','e'):
        meas = (p*(r[f'{s}_B_days']+r[f'{s}_B_wc']+r[f'{s}_B_jit'])+r[f'{s}_B_smoke'])/N
        soft = p*(r[f'{s}_B_will']+r[f'{s}_B_cont'])/N
        net_all = r[f'{s}_net']/N; net_meas = net_all - soft
        before = net_all if view=='All benefits' else net_meas
        gap = max(0, -before)
        elig_tax = (r[f'{s}_cap']+p*r[f'{s}_replen'])/N
        hold = (r[f'{s}_cap']+r[f'{s}_store']+r[f'{s}_mgmt'])/N
        if s=='n':
            exp_ann = r['n_init']*(1-r['rot_n95'])*sff(d,r['L_n95'])/N
            prog_c = (r['ready_ann']+p*r['onboard_event'])/N
            def capL(rate): return r['n_init']*(r['rot_n95']*rate+(1-r['rot_n95'])*crf(rate,r['L_n95']))
        else:
            ro = r['rot_ehmr']
            exp_ann = (r['e_face_val']*(1-ro)*sff(d,r['L_face'])+r['e_filt_val']*(1-ro)*sff(d,r['L_filt']))/N
            smoke_prog = r['smoke_days']*N*r['smoke_share']*r['t_clean']/60*r['comp_hr'] + (N*r['smoke_share']*(1-r['ready'])*r['c_med']/r['reeval'] if r['smoke_days']>0 else 0)
            prog_c = (r['ready_ann']+p*(r['onboard_event']+r['e_clean'])+smoke_prog)/N
            def capL(rate): return r['e_face_val']*(ro*rate+(1-ro)*crf(rate,r['L_face']))+r['e_filt_val']*(ro*rate+(1-ro)*crf(rate,r['L_filt']))
        loan_worth = (r[f'{s}_cap']-capL(max(0.0001,d-cut)))/N
        # needed loan cut by grid
        need_loan = 0
        if gap>0:
            need_loan = 'Not enough alone'
            for k in range(1, round(d*1000)):
                c = k/1000
                if (r[f'{s}_cap']-capL(d-c))/N >= gap: need_loan = c; break
        ciw = soft if view=='Measurable only' else 0
        worth = dict(tax=tax*elig_tax, reimb=reimb*hold, grant=grant, loan=loan_worth, buy=buy*exp_ann, liab=liab, pen=pen, prog=prog*prog_c, ci=ciw)
        def need(base): return 0 if gap<=0 else ('Not enough alone' if base<=0 or gap/base>1 else gap/base)
        needed = dict(tax=need(elig_tax), reimb=need(hold), grant=gap, loan=need_loan, buy=need(exp_ann), liab=gap, pen=gap, prog=need(prog_c))
        val = sum(v for k,v in worth.items() if k!='ci') + (ciw if ci=='Yes' else 0)
        soc = (r[f'{s}_soc_net'] - (0 if view=='All benefits' else p*(r[f'{s}_B_will']+r[f'{s}_B_cont'])))/N
        out[s] = dict(meas=meas, soft=soft, cost=r[f'{s}_cost']/N, net_all=net_all, net_meas=net_meas, before=before, gap=gap,
                      elig_tax=elig_tax, hold=hold, exp_ann=exp_ann, prog_c=prog_c, soc=soc, value=val, after=before+val, worth=worth, needed=needed)
    return out
if __name__ == '__main__':
    import pprint
    pprint.pprint(lev(evaluate(base_params())), width=140)
