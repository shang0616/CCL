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
    if(!tick(c)) { MARK_SPAN(c,45,51); goto cleanup; }
    r1 = from_i64_bits(UINT64_C(100000));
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
    if(!tick(c)) { MARK_SPAN(c,75,79); goto cleanup; }
    put_ref(c,&r3,borrow_ref(s0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,69,74); goto cleanup; }
    MARK_SPAN(c,69,74);
    put_ref(c,&r4,clone_ref(c,r3));
    drop_ref(c,&r3);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,56,59); goto cleanup; }
    put_ref(c,&s1,move_ref(&r4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,94,95); goto cleanup; }
    r5 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,101,107); goto cleanup; }
    put_ref(c,&r6,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,97,100); goto cleanup; }
    r7 = (int64_t)r6.buffer->len;
    drop_ref(c,&r6);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
    s2=r5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b1;
b1: ;
    if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
    r8 = s2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
    r9 = r8 < r7;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r9) goto b2; else goto b3;
b2: ;
    if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
    put_ref(c,&r10,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,137,138); goto cleanup; }
    r11 = s2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
    MARK_SPAN(c,130,136);
    r12 = get_i64(c,r10,r11);
    drop_ref(c,&r10);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,142,143); goto cleanup; }
    r13 = from_i64_bits(UINT64_C(2));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
    MARK_SPAN(c,130,136);
    r14 = mul_i64(c,r12,r13);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,146,147); goto cleanup; }
    r15 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,130,136); goto cleanup; }
    MARK_SPAN(c,130,136);
    r16 = add_i64(c,r14,r15);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,118,121); goto cleanup; }
    s3=r16;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,160,163); goto cleanup; }
    put_ref(c,&r17,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,172,173); goto cleanup; }
    r18 = s2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,175,180); goto cleanup; }
    r19 = s3;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,156,159); goto cleanup; }
    MARK_SPAN(c,156,159);
    set_i64(c,r17,r18,r19);
    drop_ref(c,&r17);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,156,159); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,156,159); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
    r21 = s2;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
    r22 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
    MARK_SPAN(c,85,88);
    r23 = add_i64(c,r21,r22);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
    s2=r23;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b1;
b3: ;
    if(!tick(c)) { MARK_SPAN(c,85,88); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,201,202); goto cleanup; }
    r24 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,204,210); goto cleanup; }
    r25 = from_i64_bits(UINT64_C(100000));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,201,202); goto cleanup; }
    MARK_SPAN(c,201,202);
    put_ref(c,&r26,allocate_ref(c,r24>=r25 ? 0 : (uint64_t)r25-(uint64_t)r24));
    if(c->fault) goto cleanup;
    for(size_t i=0;i<r26.buffer->len;++i) { if(!tick(c)) goto cleanup; r26.buffer->data[i]=from_i64_bits((uint64_t)r24+i); }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,186,189); goto cleanup; }
    put_ref(c,&s4,move_ref(&r26));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,227,228); goto cleanup; }
    r27 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,215,218); goto cleanup; }
    s5=r27;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,242,243); goto cleanup; }
    r28 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,249,255); goto cleanup; }
    put_ref(c,&r29,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,245,248); goto cleanup; }
    r30 = (int64_t)r29.buffer->len;
    drop_ref(c,&r29);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
    s6=r28;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b4;
b4: ;
    if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
    r31 = s6;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
    r32 = r31 < r30;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r32) goto b5; else goto b6;
b5: ;
    if(!tick(c)) { MARK_SPAN(c,278,284); goto cleanup; }
    put_ref(c,&r33,borrow_ref(s1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,285,286); goto cleanup; }
    r34 = s6;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,278,284); goto cleanup; }
    MARK_SPAN(c,278,284);
    r35 = get_i64(c,r33,r34);
    drop_ref(c,&r33);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,266,269); goto cleanup; }
    s7=r35;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
    r36 = s7;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,307,308); goto cleanup; }
    r37 = from_i64_bits(UINT64_C(3));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
    MARK_SPAN(c,299,304);
    r38 = div_i64(c,r36,r37,true);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,312,313); goto cleanup; }
    r39 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,299,304); goto cleanup; }
    r40 = r38 == r39;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r40) goto b7; else goto b8;
b6: ;
    if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,405,406); goto cleanup; }
    r51 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,393,396); goto cleanup; }
    s8=r51;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,420,421); goto cleanup; }
    r52 = from_i64_bits(UINT64_C(0));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,423,428); goto cleanup; }
    r53 = s5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
    s9=r52;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b10;
b7: ;
    if(!tick(c)) { MARK_SPAN(c,331,334); goto cleanup; }
    put_ref(c,&r41,borrow_ref(s4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,345,350); goto cleanup; }
    r42 = s5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,352,357); goto cleanup; }
    r43 = s7;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,327,330); goto cleanup; }
    MARK_SPAN(c,327,330);
    set_i64(c,r41,r42,r43);
    drop_ref(c,&r41);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,327,330); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,379,384); goto cleanup; }
    r45 = s5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,387,388); goto cleanup; }
    r46 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,379,384); goto cleanup; }
    MARK_SPAN(c,379,384);
    r47 = add_i64(c,r45,r46);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,371,376); goto cleanup; }
    s5=r47;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b9;
b8: ;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b9;
b9: ;
    if(!tick(c)) { MARK_SPAN(c,296,298); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
    r48 = s6;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
    r49 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
    MARK_SPAN(c,233,236);
    r50 = add_i64(c,r48,r49);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,233,236); goto cleanup; }
    s6=r50;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b4;
b10: ;
    if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
    r54 = s9;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
    r55 = r54 < r53;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    if(r55) goto b11; else goto b12;
b11: ;
    if(!tick(c)) { MARK_SPAN(c,446,451); goto cleanup; }
    r56 = s8;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,454,462); goto cleanup; }
    put_ref(c,&r57,borrow_ref(s4));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,463,464); goto cleanup; }
    r58 = s9;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,454,462); goto cleanup; }
    MARK_SPAN(c,454,462);
    r59 = get_i64(c,r57,r58);
    drop_ref(c,&r57);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,446,451); goto cleanup; }
    MARK_SPAN(c,446,451);
    r60 = add_i64(c,r56,r59);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,438,443); goto cleanup; }
    s8=r60;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
    r61 = s9;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
    r62 = from_i64_bits(UINT64_C(1));
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
    MARK_SPAN(c,411,414);
    r63 = add_i64(c,r61,r62);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
    s9=r63;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,0,0); goto cleanup; }
    goto b10;
b12: ;
    if(!tick(c)) { MARK_SPAN(c,411,414); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,476,481); goto cleanup; }
    r64 = s8;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,470,475); goto cleanup; }
    MARK_SPAN(c,470,475);
    print_i64(c,r64);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,470,475); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,493,498); goto cleanup; }
    r66 = s5;
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,487,492); goto cleanup; }
    MARK_SPAN(c,487,492);
    print_i64(c,r66);
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,487,492); goto cleanup; }
    if(c->fault) goto cleanup;
    if(!tick(c)) { MARK_SPAN(c,487,492); goto cleanup; }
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
