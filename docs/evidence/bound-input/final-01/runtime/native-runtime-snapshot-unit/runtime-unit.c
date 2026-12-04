#define CCL_HOST_INPUT 1
#include "runtime.h"
int main(void) {
Context c=new_context(); c.input_path="D:\\ccl\\target\\bound-input-tests\\cbb51a80bc3276a13f1b\\snapshot.txt";
Ref a=read_bound_i64(&c); unsigned char *snapshot=c.input_bytes;
FILE *f=fopen("D:\\ccl\\target\\bound-input-tests\\cbb51a80bc3276a13f1b\\snapshot.txt","wb"); if(!f)return 3; fputs("9",f); fclose(f);
Ref b=read_bound_i64(&c); bool ok=!c.fault && a.buffer!=b.buffer && snapshot==c.input_bytes
&& a.buffer->len==3 && b.buffer->len==3 && b.buffer->data[0]==1;
drop_ref(&c,&b);drop_ref(&c,&a);release_input(&c);
ok=ok && !c.live_buffers && !c.live_bytes && !c.input_bytes;
puts(ok?"snapshot, independent owners and cleanup: pass":"fail");return ok?0:1; }
