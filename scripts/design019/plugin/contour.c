/* FieldContour: original mono/stereo-linked independent channels soft saturation.
   Minimal ABI declarations for the LV2 core descriptor interface. */
#include <stdint.h>
#include <stdlib.h>
#include <math.h>

#ifdef _WIN32
#define EXPORT __declspec(dllexport)
#else
#define EXPORT __attribute__((visibility("default")))
#endif
typedef void *Handle;
typedef struct Feature Feature;
typedef struct Descriptor Descriptor;
struct Descriptor {
    const char *URI;
    Handle (*instantiate)(const Descriptor *, double, const char *, const Feature * const *);
    void (*connect_port)(Handle, uint32_t, void *);
    void (*activate)(Handle);
    void (*run)(Handle, uint32_t);
    void (*deactivate)(Handle);
    void (*cleanup)(Handle);
    const void *(*extension_data)(const char *);
};
enum { IN_L, IN_R, OUT_L, OUT_R, DRIVE, MIX, LEVEL, PORTS };
typedef struct { float *p[PORTS]; } Instance;
static Handle create(const Descriptor *d,double sr,const char *path,const Feature *const *f) {
    (void)d; (void)path; (void)f;
    return isfinite(sr) && sr > 0.0 ? calloc(1,sizeof(Instance)) : NULL;
}
static void connect(Handle h,uint32_t i,void *p) { if(h && i<PORTS)((Instance*)h)->p[i]=p; }
static float ctl(const float *ptr,float def,float lo,float hi) {
    float x=ptr ? *ptr : def; return !isfinite(x) ? def : fminf(hi,fmaxf(lo,x));
}
static float shape(float x,float drive,float wet,float level,float norm) {
    if(!isfinite(x))return 0.0f;
    /* Bypass exactly when dry; clamp only the wet saturation input to avoid overflow. */
    if(wet==0.0f)return x*level;
    float clipped=fminf(16.0f,fmaxf(-16.0f,x));
    return level*((1.0f-wet)*x+wet*tanhf(clipped*drive)/norm);
}
static void run(Handle h,uint32_t n) {
    Instance *s=h;if(!s)return;
    float d=ctl(s->p[DRIVE],3.0f,1.0f,8.0f),w=ctl(s->p[MIX],0.75f,0.0f,1.0f),l=ctl(s->p[LEVEL],0.8f,0.0f,1.0f),norm=tanhf(d);
    for(uint32_t i=0;i<n;i++){
        float left=s->p[IN_L]?s->p[IN_L][i]:0.0f,right=s->p[IN_R]?s->p[IN_R][i]:0.0f;
        if(s->p[OUT_L])s->p[OUT_L][i]=shape(left,d,w,l,norm);
        if(s->p[OUT_R])s->p[OUT_R][i]=shape(right,d,w,l,norm);
    }
}
static void cleanup(Handle h) { free(h); }
static const void *extension(const char *uri) { (void)uri;return NULL; }
static const Descriptor plugin={"urn:fieldlab:contour:1",create,connect,NULL,run,NULL,cleanup,extension};
EXPORT const Descriptor *lv2_descriptor(uint32_t index) {return index==0?&plugin:NULL;}
