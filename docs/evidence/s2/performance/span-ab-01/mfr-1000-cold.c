/* AUTOMATIC Core IR subset lowering v2; runtime helpers handwritten. */
#include "runtime.h"
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result);
static bool fn0(Context *c, size_t depth, size_t site_start, size_t site_end, uint8_t *result) {
    int64_t r0 = 0;
    int64_t r1 = 0;
    Ref r2 = {NULL,false};
    Ref r3 = {NULL,false};
    Ref r4 = {NULL,false};
    int64_t r5 = 0;
    Ref r6 = {NULL,false};
    int64_t r7 = 0;
    int64_t r8 = 0;
    bool r9 = 0;
    Ref r10 = {NULL,false};
    int64_t r11 = 0;
    int64_t r12 = 0;
    int64_t r13 = 0;
    int64_t r14 = 0;
    int64_t r15 = 0;
    int64_t r16 = 0;
    Ref r17 = {NULL,false};
    int64_t r18 = 0;
    int64_t r19 = 0;
    uint8_t r20 = 0;
    int64_t r21 = 0;
    int64_t r22 = 0;
    int64_t r23 = 0;
    int64_t r24 = 0;
    int64_t r25 = 0;
    Ref r26 = {NULL,false};
    int64_t r27 = 0;
    int64_t r28 = 0;
    Ref r29 = {NULL,false};
    int64_t r30 = 0;
    int64_t r31 = 0;
    bool r32 = 0;
    Ref r33 = {NULL,false};
    int64_t r34 = 0;
    int64_t r35 = 0;
    int64_t r36 = 0;
    int64_t r37 = 0;
    int64_t r38 = 0;
    int64_t r39 = 0;
    bool r40 = 0;
    Ref r41 = {NULL,false};
    int64_t r42 = 0;
    int64_t r43 = 0;
    uint8_t r44 = 0;
    int64_t r45 = 0;
    int64_t r46 = 0;
    int64_t r47 = 0;
    int64_t r48 = 0;
    int64_t r49 = 0;
    int64_t r50 = 0;
    int64_t r51 = 0;
    int64_t r52 = 0;
    int64_t r53 = 0;
    int64_t r54 = 0;
    bool r55 = 0;
    int64_t r56 = 0;
    Ref r57 = {NULL,false};
    int64_t r58 = 0;
    int64_t r59 = 0;
    int64_t r60 = 0;
    int64_t r61 = 0;
    int64_t r62 = 0;
    int64_t r63 = 0;
    int64_t r64 = 0;
    uint8_t r65 = 0;
    int64_t r66 = 0;
    uint8_t r67 = 0;
    Ref s0 = {NULL,false};
    Ref s1 = {NULL,false};
    int64_t s2 = 0;
    int64_t s3 = 0;
    Ref s4 = {NULL,false};
    int64_t s5 = 0;
    int64_t s6 = 0;
    int64_t s7 = 0;
    int64_t s8 = 0;
    int64_t s9 = 0;
    if(depth>=c->depth_limit) { c->span_start=site_start; c->span_end=site_end; fail(c,"E_DEPTH"); goto cleanup; }
    goto b0;
b0: ;
    if(!tick(c)) { MARK_SPAN(c,42,43); goto cleanup; }
    r0 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,45,49); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(1000));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,42,43); goto cleanup; }
    MARK_SPAN(c,42,43);
    put_ref(c,&r2,allocate_ref(c,r0>=r1 ? 0 : (uint64_t)r1-(uint64_t)r0));
    if(c->fault) goto cleanup;
    for(size_t i=0;i<r2.buffer->len;++i) { if(!tick(c)) goto cleanup; r2.buffer->data[i]=from_i64_bits((uint64_t)r0+i); }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,31,34); goto cleanup; }
    put_ref(c,&s0,move_ref(&r2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,73,77); goto cleanup; }
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,67,72); goto cleanup; }
    MARK_SPAN(c,67,72);
    put_ref(c,&r4,clone_ref(c,r3));
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,54,57); goto cleanup; }
    put_ref(c,&s1,move_ref(&r4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,92,93); goto cleanup; }
    r5 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,99,105); goto cleanup; }
    put_ref(c,&r6,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,95,98); goto cleanup; }
    r7 = (int64_t)r6.buffer->len;
    drop_ref(c,&r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,83,86); goto cleanup; }
    s2=r5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b1;
b1: ;
    if(!tick(c)) { MARK_SPAN(c,83,86); goto cleanup; }
    r8 = s2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,83,86); goto cleanup; }
    r9 = r8 < r7;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r9) goto b2; else goto b3;
b2: ;
    if(!tick(c)) { MARK_SPAN(c,128,134); goto cleanup; }
    put_ref(c,&r10,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,135,136); goto cleanup; }
    r11 = s2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,128,134); goto cleanup; }
    MARK_SPAN(c,128,134);
    r12 = get_i64(c,r10,r11);
    drop_ref(c,&r10);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,140,141); goto cleanup; }
    r13 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,128,134); goto cleanup; }
    MARK_SPAN(c,128,134);
    r14 = mul_i64(c,r12,r13);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,144,145); goto cleanup; }
    r15 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,128,134); goto cleanup; }
    MARK_SPAN(c,128,134);
    r16 = add_i64(c,r14,r15);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,116,119); goto cleanup; }
    s3=r16;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,158,161); goto cleanup; }
    put_ref(c,&r17,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,170,171); goto cleanup; }
    r18 = s2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,173,178); goto cleanup; }
    r19 = s3;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,154,157); goto cleanup; }
    MARK_SPAN(c,154,157);
    set_i64(c,r17,r18,r19);
    drop_ref(c,&r17);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,154,157); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,154,157); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,83,86); goto cleanup; }
    r21 = s2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,83,86); goto cleanup; }
    r22 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,83,86); goto cleanup; }
    MARK_SPAN(c,83,86);
    r23 = add_i64(c,r21,r22);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,83,86); goto cleanup; }
    s2=r23;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b1;
b3: ;
    if(!tick(c)) { MARK_SPAN(c,83,86); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,199,200); goto cleanup; }
    r24 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,202,206); goto cleanup; }
    r25 = from_i64_bits(UINT64_C(1000));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,199,200); goto cleanup; }
    MARK_SPAN(c,199,200);
    put_ref(c,&r26,allocate_ref(c,r24>=r25 ? 0 : (uint64_t)r25-(uint64_t)r24));
    if(c->fault) goto cleanup;
    for(size_t i=0;i<r26.buffer->len;++i) { if(!tick(c)) goto cleanup; r26.buffer->data[i]=from_i64_bits((uint64_t)r24+i); }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,184,187); goto cleanup; }
    put_ref(c,&s4,move_ref(&r26));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,223,224); goto cleanup; }
    r27 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,211,214); goto cleanup; }
    s5=r27;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,238,239); goto cleanup; }
    r28 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,245,251); goto cleanup; }
    put_ref(c,&r29,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,241,244); goto cleanup; }
    r30 = (int64_t)r29.buffer->len;
    drop_ref(c,&r29);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,229,232); goto cleanup; }
    s6=r28;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b4;
b4: ;
    if(!tick(c)) { MARK_SPAN(c,229,232); goto cleanup; }
    r31 = s6;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,229,232); goto cleanup; }
    r32 = r31 < r30;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r32) goto b5; else goto b6;
b5: ;
    if(!tick(c)) { MARK_SPAN(c,274,280); goto cleanup; }
    put_ref(c,&r33,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,281,282); goto cleanup; }
    r34 = s6;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,274,280); goto cleanup; }
    MARK_SPAN(c,274,280);
    r35 = get_i64(c,r33,r34);
    drop_ref(c,&r33);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,262,265); goto cleanup; }
    s7=r35;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,295,300); goto cleanup; }
    r36 = s7;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,303,304); goto cleanup; }
    r37 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,295,300); goto cleanup; }
    MARK_SPAN(c,295,300);
    r38 = div_i64(c,r36,r37,true);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,308,309); goto cleanup; }
    r39 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,295,300); goto cleanup; }
    r40 = r38 == r39;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r40) goto b7; else goto b8;
b6: ;
    if(!tick(c)) { MARK_SPAN(c,229,232); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,401,402); goto cleanup; }
    r51 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,389,392); goto cleanup; }
    s8=r51;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,416,417); goto cleanup; }
    r52 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,419,424); goto cleanup; }
    r53 = s5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,407,410); goto cleanup; }
    s9=r52;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b10;
b7: ;
    if(!tick(c)) { MARK_SPAN(c,327,330); goto cleanup; }
    put_ref(c,&r41,borrow_ref(s4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,341,346); goto cleanup; }
    r42 = s5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,348,353); goto cleanup; }
    r43 = s7;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,323,326); goto cleanup; }
    MARK_SPAN(c,323,326);
    set_i64(c,r41,r42,r43);
    drop_ref(c,&r41);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,323,326); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,375,380); goto cleanup; }
    r45 = s5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,383,384); goto cleanup; }
    r46 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,375,380); goto cleanup; }
    MARK_SPAN(c,375,380);
    r47 = add_i64(c,r45,r46);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,367,372); goto cleanup; }
    s5=r47;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b9;
b8: ;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b9;
b9: ;
    if(!tick(c)) { MARK_SPAN(c,292,294); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,229,232); goto cleanup; }
    r48 = s6;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,229,232); goto cleanup; }
    r49 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,229,232); goto cleanup; }
    MARK_SPAN(c,229,232);
    r50 = add_i64(c,r48,r49);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,229,232); goto cleanup; }
    s6=r50;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b4;
b10: ;
    if(!tick(c)) { MARK_SPAN(c,407,410); goto cleanup; }
    r54 = s9;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,407,410); goto cleanup; }
    r55 = r54 < r53;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r55) goto b11; else goto b12;
b11: ;
    if(!tick(c)) { MARK_SPAN(c,442,447); goto cleanup; }
    r56 = s8;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,450,458); goto cleanup; }
    put_ref(c,&r57,borrow_ref(s4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,459,460); goto cleanup; }
    r58 = s9;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,450,458); goto cleanup; }
    MARK_SPAN(c,450,458);
    r59 = get_i64(c,r57,r58);
    drop_ref(c,&r57);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,442,447); goto cleanup; }
    MARK_SPAN(c,442,447);
    r60 = add_i64(c,r56,r59);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,434,439); goto cleanup; }
    s8=r60;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,407,410); goto cleanup; }
    r61 = s9;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,407,410); goto cleanup; }
    r62 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,407,410); goto cleanup; }
    MARK_SPAN(c,407,410);
    r63 = add_i64(c,r61,r62);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,407,410); goto cleanup; }
    s9=r63;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b10;
b12: ;
    if(!tick(c)) { MARK_SPAN(c,407,410); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,472,477); goto cleanup; }
    r64 = s8;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,466,471); goto cleanup; }
    MARK_SPAN(c,466,471);
    print_i64(c,r64);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,466,471); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,489,494); goto cleanup; }
    r66 = s5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,483,488); goto cleanup; }
    MARK_SPAN(c,483,488);
    print_i64(c,r66);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,483,488); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,483,488); goto cleanup; }
    clear_refs(c,(Ref*[]){&s4,&s1,&s0},3);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    *result = 0;
    goto cleanup;
cleanup: ;
    clear_refs(c,(Ref*[]){&r2,&r3,&r4,&r6,&r10,&r17,&r26,&r29,&r33,&r41,&r57,&s0,&s1,&s4},14);
    return !c->fault;
}
int main(int argc,char **argv) { Context c=new_context(); if(!options(&c,argc,argv)) return 2;
fesetround(FE_TONEAREST); double start=now_ns(); uint8_t unit=0;
if(c.depth_limit>64) fail(&c,"E_LIMIT_CONFIG"); else fn0(&c,0,0,0,&unit);
double elapsed=now_ns()-start; emit_result(&c,elapsed); return c.fault ? 1 : 0; }
