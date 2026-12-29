shader_type spatial;
render_mode unshaded,cull_disabled,fog_disabled;
#include "res://terrain/air.gdshaderinc"
#include "res://terrain/shadow.gdshaderinc"
#include "res://terrain/sample.gdshaderinc"
uniform sampler2D wind : repeat_enable,filter_linear_mipmap;
uniform sampler2D grain : repeat_enable,filter_linear_mipmap;
varying vec3 world;
void vertex(){world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;}
void fragment(){
 vec3 d=world-CAMERA_POSITION_WORLD;
 float dist=length(d);
 d=normalize(d);
 vec2 uv=world.xz;
 vec2 c=vec2(TIME*.037,TIME*.023);
 vec2 drift=uv*mat2(vec2(.76,.65),vec2(-.65,.76));
 vec3 a=texture(wind,uv/97.+c*.47).rgb;
 vec3 b=texture(wind,drift/47.-c.yx*.714).rgb;
 vec3 u=texture(wind,drift/419.+c*.159).rgb;
 vec3 v=texture(wind,uv/1046.-c*.063).rgb;
 vec3 rip=texture(wind,drift/13.+c.yx*1.523).rgb;
 float bed=elev(world.xz);
 vec2 off=(a.rg+b.gr*.59+u.rg*.61+v.rg*.428+rip.gr*.69)-vec2(1.659);
 vec3 normal=normalize(vec3(off.x*.274,.947,off.y*.388));
 vec3 r=reflect(d,normal);
 float facing=unit(-dot(d,normal));
 float fres=.054+pow(1.-facing,3.8)*.751;
 vec4 n=texture(grain,uv/2694.);
 float shallows=smoothstep(-92.,-4.,bed+n.b*11.);
 vec3 deep=mix(vec3(.019,.124,.202),vec3(.04,.215,.275),n.r);
 vec3 water=mix(deep,vec3(.072,.434,.478)+n.g*.044,shallows*.8);
 water*=ambient_tint+sunlight*.452;
 water+=vec3(.017,.028,.035)*(u.b+v.b-.959)*light_level;
 water=mix(water,high_sky(r),fres);
 float spec=unit(dot(r,sun_dir));
 float sun_disk=(pow(spec,874.)*1.74+pow(spec,114.)*.248);
 water+=sunlight*sun_disk*(.36+.64*min(1.,light_level+.224));
 // shore breakers, retreating lace and intermittent whitecaps
 float pulse=sin(bed*1.087-TIME*1.71+u.b*4.+a.b*1.15);
 float foam=smoothstep(-7.,1.4,bed+1.*pulse)*smoothstep(.43,1.03,.46*pulse+b.b*.49+a.b*.53);
 foam=max(foam,smoothstep(-1.95,.007,bed)*.838);
 float caps=smoothstep(.856,.996,a.b*.46+b.b*.17+u.b*.37);
 water=mix(water,vec3(.857,.928,.945)*lighting(normal),unit(foam+caps*.64));
 float farsea=smoothstep(19200.,28500.,dist);
 ALBEDO=mix(distance_fog(water*cover(world),world,CAMERA_POSITION_WORLD),atmo(d),farsea);
}
