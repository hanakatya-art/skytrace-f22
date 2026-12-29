shader_type sky;
void sky(){
 vec3 v=EYEDIR;
 vec3 col=mix(vec3(.049,.079,.11),vec3(.372,.432,.51),pow(max(0.,v.y),.48));
 vec2 uv=v.xz/max(.08,abs(v.y));
 vec2 top=abs(uv-vec2(-.41,-.18));
 float panel=(1.-smoothstep(.113,.165,top.x))*(1.-smoothstep(.53,.618,top.y));
 float fill=(1.-smoothstep(.083,.111,abs(uv.x-.56)))*(1.-smoothstep(.683,.723,abs(uv.y)));
 col+=(vec3(.787,.884,.932)*panel+vec3(.957,.78,.56)*fill)*(.42+max(.0,v.y)*.53);
 float wall=dot(v,normalize(vec3(1.,.119,-.09)));
 col+=vec3(.558,.647,.746)*smoothstep(.777,.995,wall);
 col+=vec3(.272,.349,.39)*(1.-smoothstep(.015,.051,abs(v.y-.261)));
 COLOR=col;
}
