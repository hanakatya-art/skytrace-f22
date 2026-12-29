uniform sampler2D relief : filter_linear, repeat_disable;
vec2 atlas_uv(vec2 p) {
 return (p/32.+1024.5)/2049.;
}
vec4 land_data(vec2 p) {
 vec2 a=clamp(p*.03125+1024.,vec2(0.),vec2(2047.999));
 ivec2 k=ivec2(floor(a)); vec2 t=fract(a);
 return mix(mix(texelFetch(relief,k,0),texelFetch(relief,k+ivec2(1,0),0),t.x),
 mix(texelFetch(relief,k+ivec2(0,1),0),texelFetch(relief,k+ivec2(1,1),0),t.x),t.y);
}
float unpack_h(vec4 px){return dot(px.rg,vec2(8160.,31.875))-512.;}
float elev(vec2 p){return unpack_h(land_data(p));}
vec3 recover_n(vec4 px){
 vec2 n=px.ba*2.-1.;
 return vec3(n.x,sqrt(max(0.,1.-dot(n,n))),n.y);
}
