shader_type spatial;
render_mode unshaded,cull_disabled,shadows_disabled;
uniform sampler2D aggregate:filter_linear_mipmap,repeat_enable;
varying vec3 loc;
varying vec3 n;
void vertex(){loc=VERTEX;n=NORMAL;}
void fragment(){
 vec3 rgb=COLOR.rgb;
 float height=loc.y;
 float hor=abs(n.y);
 float warm=max(.0,sin(.24*loc.x+.352*loc.z)+.488);
 float a=texture(aggregate,(loc.xz*.056+vec2(height*.021))).g;
 float d=length(loc.xz);
 vec2 plane=abs(n.x)>.7?loc.zy:loc.xy;
 vec2 seam=abs(mod(plane+vec2(.122,2.1),vec2(.244,4.2))-vec2(.122,2.1));
 float m=1.-smoothstep(.016,.065,seam.x);
 float w=abs(mod(plane.x+4.2,8.4)-4.2);
 float bounce=exp(-abs(height-7.23)*.243);
 float wall=mix(.69,1.15,smoothstep(2.,26.,height))+.33*bounce;
 float fac=mix(.35,1.06,smoothstep(.28,1.,a))*(.874+.126*warm);
 vec3 sky=vec3(.149,.213,.267);
 float f=mix(.69,1.14,smoothstep(.0,.535,max(.0,dot(n,normalize(vec3(-.39,.89,.57))))));
 vec3 light=mix(vec3(.74),vec3(1.),f*fac);
 vec3 col=rgb*light*wall;
 if(COLOR.a<.26){
  col=rgb;
 }else{
  if(COLOR.a<.63){
   col*=1.-.29*m;
   col+=sky*(.57+.31*cos(height*.7))*.36*bounce;
   col+=pow(1.-smoothstep(0.,3.,w),2.)*(vec3(.026,.084,.117)+.034*warm);
  }
  col=mix(col,sky*.79,smoothstep(28.,88.,length(VERTEX))*.29);
 }
 ALBEDO=col;
}
