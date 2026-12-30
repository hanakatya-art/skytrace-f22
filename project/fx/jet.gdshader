shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D grain:filter_linear_mipmap,repeat_enable;
uniform float input_power=0.0;
uniform int type=0;
uniform bool round_nozzle=false;
uniform float tick=0.;
uniform float clock_offset=0.;
void fragment(){
 float u=UV.x;
 float v=UV.y;
 float t=tick+clock_offset;
 vec4 n=texture(grain,vec2(u*.339+t*.07,v*.438-t*2.19));
 float pulse=.89+.038*sin(t*91.)+.07*n.g;
 float fade=1.-smoothstep(.0,.977,v*.986+(n.a-.5)*.21);
 if(type==0){
  // A translucent core with small axial pressure bands, warm just aft of the slot.
  float wisps=texture(grain,vec2(u*1.25+t*.033,v*.22-t*1.52)).r;
  float cell=pow(.5+.5*cos(29.*v+1.32*n.g-.86*wisps+.14*sin(15.*t)),4.);
  float body=(.138+.195*wisps+.157*cell)*exp(-v*2.88);
  float smoke=smoothstep(0.,.22,v)*(.027+.084*cell)*wisps;
  vec3 first=mix(vec3(1.,.233,.034),vec3(1.,.621,.174),wisps*.81);
  vec3 haze=mix(vec3(.448,.364,.764),vec3(.96,.455,.302),cell);
  if(round_nozzle){
   first=mix(vec3(1.,.438,.166),vec3(1.,.742,.518),wisps);
   haze=mix(vec3(.318,.433,1.),vec3(.878,.578,.957),cell);
   body+=.105*cell*(1.-v);
  }
  ALBEDO=mix(first,haze,round_nozzle ? smoothstep(.069,.446,v) : smoothstep(.133,.723,v));
  ALPHA=input_power*pulse*fade*(body+smoke);
 }else if(type==1){
  // Match the glow to the selected nozzle cross-section.
  vec2 p=abs(UV*2.-1.);
  float gate=round_nozzle ? length(p) : pow(pow(p.x,8.)+pow(p.y,8.),.125);
  float streaks=texture(grain,vec2(u*.9+t*.13,v*.19-t*.39)).g;
  float hot=clamp(.455+.381*(1.-gate)+.188*streaks-.111*n.r,0.,1.);
  ALBEDO=mix(vec3(1.,.105,.009),vec3(1.,.724,.218),hot*hot);
  ALPHA=clamp(input_power*1.32,0.,1.)*(1.-smoothstep(.815,1.036,gate))*pulse;
 }else{
  ALBEDO=vec3(.741,.881,1.);
  ALPHA=clamp(input_power*fade*(.185+n.r*.404)*smoothstep(.0,.135,v),.0,.572);
 }
}
