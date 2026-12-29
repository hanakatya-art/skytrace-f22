shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,depth_test_disabled,fog_disabled,shadows_disabled;
#include "res://terrain/air.gdshaderinc"
uniform sampler2D depth_tex:hint_depth_texture,filter_nearest,repeat_disable;
uniform sampler3D density:filter_linear,repeat_enable;
uniform sampler2D grain:filter_linear_mipmap,repeat_enable;
uniform int quality=1;
void vertex(){
 POSITION=vec4(VERTEX.xy,1.,1.);
}
void fragment(){
 // Reconstruct a finite view ray using the GL depth convention (reverse Z).
 float raw=textureLod(depth_tex,SCREEN_UV,0.).r;
 vec4 depth=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,raw*2.-1.,1.);
 vec3 dx=depth.xyz/max(depth.w,.0000002);
 vec3 ray=normalize((INV_VIEW_MATRIX*vec4(dx,0.)).xyz);
 float dist=min(length(dx),35000.);
 vec3 camera=CAMERA_POSITION_WORLD;
 float base=2610.-1260.*weather;
 float height=2710.+391.*weather;
 float vy=abs(ray.y)>.000001?ray.y:.000001;
 float n=(base-camera.y)/vy;
 float f=(base+height-camera.y)/vy;
 float start=max(.0,min(n,f));
 float stop=min(dist,max(n,f));
 float span=max(.0,stop-start);
 vec3 color=vec3(0.);
 float blend=.0;
 if(span>1.){
  float phase=fract(52.982*fract(dot(floor(FRAGCOORD.xy),vec2(.06711056,.00583715))));
  int max_count=quality==2?98:49;
  int count=int(clamp(span/(quality==2?90.:150.)+phase,12.,float(max_count)));
  float step0=span/float(count);

  float j=start;
  float near_sun=pow(unit(dot(ray,sun_dir)),5.);
  vec3 sbase=atmo(ray);
  vec3 rim=sunlight*.263*near_sun;
  float dusk=step(.5,lights_on)*(1.-step(.98,lights_on));
  float cum=0.;
  for(int i=0;i<98;i++){
   if(i>=count||cum>.991)break;
   float a0=float(i)/float(count);
   float b0=float(i+1)/float(count);
   float s0=.351*a0+.649*a0*a0;
   float s1=.351*b0+.649*b0*b0;
   float si=fract(phase+.61803398*float(i));
   step0=(s1-s0)*span;
   j=start+span*mix(s0,s1,.093+.814*si);
   vec3 p=camera+ray*j;
   vec2 uv=(p.xz+vec2(-TIME*8.31,TIME*3.25))/24250.+vec2(.806,.257);
   float h=clamp((p.y-base)/height,0.,1.);
   vec4 vol=textureLod(density,vec3(uv,h),0.);
   float mass=vol.r;
   if(weather>.5){
    vec4 extra=textureLod(density,vec3(uv*1.423+vec2(.21,.47),h),0.);
    if(extra.x>mass)vol=extra;
    mass=vol.r+.197*vol.a;
   }
   if(mass>.012){
    vec2 tangent=p.xz+vec2(.213,.747)*p.y;
    vec3 rough=textureLod(grain,tangent/3130.,2.05).rgb;
    float v=(rough.r*.59+rough.g*.137+rough.b*.276-.562);
    mass=max(.0,mass+v*min(.76,2.62*mass));
    float shade=mix(vol.g,vol.b,dusk);
    float haze0=smoothstep(1600.,24500.,j);
    float density_k=mass*.00374;
    float k=1.-exp(-step0*density_k);
    float light0=clamp(shade+v*.383-.441*(vol.a-vol.r),.0,1.);
    vec3 diffuse=ambient_tint*(.991+.144*h)+sunlight*(.189*v+.121*h+.338*light0);
    diffuse+=rim*(.464+.71*light0);
    diffuse=mix(diffuse,sbase,haze0*.807);
    float intensity=(1.-cum)*k*(1.-smoothstep(25500.,35000.,j));
    cum+=intensity;
    color+=intensity*diffuse;
   }
   
  }
  blend=cum;
 }
 ALBEDO=color/max(.001,blend);
 ALPHA=blend;
}
