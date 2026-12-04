/* RFC 0004 bounded host input. Parsing lives in this runtime, never Python. */
#ifndef CCL_HOST_INPUT_H
#define CCL_HOST_INPUT_H
#include <sys/stat.h>
#include <wchar.h>
#define INPUT_MAX_BYTES 1048576
#define INPUT_MAX_ELEMENTS 10000

static void input_json_string(const char *value) {
    putchar('"');
    for(const unsigned char *p=(const unsigned char*)value;*p;++p) {
        if(*p=='"' || *p=='\\') { putchar('\\');putchar(*p); }
        else if(*p<32) printf("\\u%04x",*p);
        else putchar(*p);
    }
    putchar('"');
}
static void release_input(Context *c) { free(c->input_bytes); c->input_bytes=NULL; }
static FILE *input_open(Context *c) {
#ifdef _WIN32
    int n=MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,c->input_path,-1,NULL,0);
    if(n<=0) return NULL;
    wchar_t *path=(wchar_t*)malloc((size_t)n*sizeof(wchar_t));
    if(!path) { fail(c,"E_ALLOC");return NULL; }
    if(!MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,c->input_path,-1,path,n)) { free(path);return NULL; }
    struct _stat64 info;
    FILE *file=(!_wstat64(path,&info) && (info.st_mode&_S_IFMT)==_S_IFREG) ? _wfopen(path,L"rb") : NULL;
    free(path);return file;
#else
    struct stat info;
    return !stat(c->input_path,&info) && S_ISREG(info.st_mode) ? fopen(c->input_path,"rb") : NULL;
#endif
}
static bool input_snapshot(Context *c) {
    if(c->input_loaded) return true;
    if(!c->input_path) { fail(c,"E_INPUT_UNBOUND");return false; }
    FILE *file=input_open(c);
    if(!file) { fail(c,"E_INPUT_IO");return false; }
    unsigned char *bytes=(unsigned char*)malloc(INPUT_MAX_BYTES+1);
    if(!bytes) { fclose(file);fail(c,"E_ALLOC");return false; }
    size_t n=fread(bytes,1,INPUT_MAX_BYTES+1,file);bool error=ferror(file)!=0;fclose(file);
    if(error || n>INPUT_MAX_BYTES) { free(bytes);fail(c,error?"E_INPUT_IO":"E_INPUT_BYTES");return false; }
    c->input_bytes=bytes;c->input_size=n;c->input_loaded=true;return true;
}
static bool input_utf8(Context *c) {
    const unsigned char *b=c->input_bytes;size_t n=c->input_size,line=1;
    for(size_t i=0;i<n;) {
        unsigned char x=b[i];
        if(x<128) { if(x=='\n') ++line; ++i;continue; }
        size_t width=0;unsigned char lo=0x80,hi=0xbf;
        if(x>=0xc2 && x<=0xdf) width=2;
        else if(x>=0xe0 && x<=0xef) { width=3;if(x==0xe0)lo=0xa0;if(x==0xed)hi=0x9f; }
        else if(x>=0xf0 && x<=0xf4) { width=4;if(x==0xf0)lo=0x90;if(x==0xf4)hi=0x8f; }
        if(!width || width>n-i || b[i+1]<lo || b[i+1]>hi) goto invalid;
        for(size_t j=2;j<width;++j) if(b[i+j]<0x80 || b[i+j]>0xbf) goto invalid;
        i+=width;continue;
invalid: c->input_line=line;fail(c,"E_INPUT_ENCODING");return false;
    }
    return true;
}
static size_t input_start(Context *c) {
    return c->input_size>=3 && !memcmp(c->input_bytes,"\xef\xbb\xbf",3) ? 3 : 0;
}
static bool input_line(Context *c,size_t *cursor,size_t *start,size_t *end) {
    if(*cursor>=c->input_size) return false;
    *start=*cursor;
    while(*cursor<c->input_size && c->input_bytes[*cursor]!='\n') ++*cursor;
    *end=*cursor;
    if(*cursor<c->input_size) { ++*cursor;if(*end>*start && c->input_bytes[*end-1]=='\r') --*end; }
    return true;
}
static const char *input_integer(const unsigned char *b,size_t start,size_t end,int64_t *out) {
    while(start<end && (b[start]==' ' || b[start]=='\t')) ++start;
    while(start<end && (b[end-1]==' ' || b[end-1]=='\t')) --end;
    bool negative=false;
    if(start<end && (b[start]=='-' || b[start]=='+')) { negative=b[start]=='-';++start; }
    if(start==end) return "E_INPUT_LINE";
    for(size_t i=start;i<end;++i) if(b[i]<'0' || b[i]>'9') return "E_INPUT_LINE";
    uint64_t limit=negative ? (uint64_t)INT64_MAX+1 : (uint64_t)INT64_MAX,value=0;
    for(size_t i=start;i<end;++i) {
        unsigned digit=b[i]-'0';
        if(value>(limit-digit)/10) return "E_INPUT_RANGE";
        value=value*10+digit;
    }
    *out=negative ? (value==(uint64_t)INT64_MAX+1 ? INT64_MIN : -(int64_t)value) : (int64_t)value;
    return NULL;
}
static Ref read_bound_i64(Context *c) {
    Ref none={NULL,false};c->input_diagnostic=true;c->input_line=0;
    if(!input_snapshot(c)) return none;
    for(size_t i=0;i<c->input_size;++i) if(!tick(c)) return none;
    if(!input_utf8(c)) return none;
    size_t cursor=input_start(c),start,end,count=0;int64_t value;
    while(input_line(c,&cursor,&start,&end)) {
        const char *error=input_integer(c->input_bytes,start,end,&value);
        if(error) { c->input_line=count+1;fail(c,error);return none; }
        if(++count>INPUT_MAX_ELEMENTS) { c->input_line=count;fail(c,"E_INPUT_ELEMENTS");return none; }
    }
    if(!count) { fail(c,"E_INPUT_EMPTY");return none; }
    Ref result=allocate_ref(c,count);
    if(c->fault) return result;
    cursor=input_start(c);size_t index=0;
    while(input_line(c,&cursor,&start,&end)) {
        if(!tick(c)) return result; /* put_ref drops this unpublished owner on Fault. */
        const char *error=input_integer(c->input_bytes,start,end,&value);
        if(error) { c->input_line=index+1;fail(c,error);return result; }
        result.buffer->data[index++]=value;
    }
    c->input_diagnostic=false;return result;
}
#ifdef _WIN32
static int input_windows_entry(int argc,wchar_t **wide,int (*run)(int,char**)) {
    char **argv=(char**)calloc((size_t)argc+1,sizeof(char*));if(!argv)return 2;
    int result=2;
    for(int i=0;i<argc;++i) {
        int n=WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,wide[i],-1,NULL,0,NULL,NULL);
        if(n<=0 || !(argv[i]=(char*)malloc((size_t)n))) goto done;
        if(!WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,wide[i],-1,argv[i],n,NULL,NULL)) goto done;
    }
    result=run(argc,argv);
done: for(int i=0;i<argc;++i)free(argv[i]);free(argv);return result;
}
#endif
#endif
