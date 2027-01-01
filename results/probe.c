#include <stdio.h>
#include <string.h>
static void MN_Test(void)
{
    static const size_t size[] = {1,2,4,8,16,32,64,128,1024};
    unsigned char buf[1024];
    char name[16];
    FILE *f = fopen("mn.csv","a");
    FILE *in = fopen("checkpoint.bin","rb");
    size_t i;
    CFE_ES_CDSHandle_t h;
    CFE_Status_t reg,rc;
    if(!f || !in) return;
    for(i=0;i<sizeof(size)/sizeof(size[0]);++i)
    {
        snprintf(name,sizeof(name),"MN%lu",(unsigned long)i);
        reg=CFE_ES_RegisterCDS(&h,size[i],name);
        memset(buf,0,sizeof(buf));
        if(reg==CFE_SUCCESS){
            if(fread(buf,1,size[i],in)!=size[i]) break;
            rc=CFE_ES_CopyToCDS(h,buf);
        }else{
            rc=CFE_ES_RestoreFromCDS(buf,h);
        }
        fprintf(f,"%lu,%ld,%ld,",(unsigned long)size[i],(long)reg,(long)rc);
        for(size_t j=0;j<size[i];++j) fprintf(f,"%02x",buf[j]);
        fprintf(f,"\n");
    }
    fclose(in);
    fclose(f);
}
