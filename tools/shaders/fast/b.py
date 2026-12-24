from t import *
def cyc(r):
    m=re.search(r'cost: ([\d.]+)',r,re.I); return m[1] if m else r[:600]
U='''uniform float4 _BloomColor; uniform float4 _BloomParam; uniform float4 _BloomTex_TexelSize; uniform float4 _ColorGradingBlackLevel; uniform float4 _ColorGradingGainContrast; uniform float4 _ColorGradingHSV; uniform float4 _ColorGradingLift; uniform float4 _VignetteAdditiveColor; uniform float4 _VignetteAdditiveColor2; uniform float4 _VignetteBokehCenter; uniform float4 _VignetteBokehParams; uniform float4 _VignetteCenter; uniform float4 _VignetteColor; uniform float4 _VignetteColor2; uniform float4 _VignetteParams;
uniform sampler2D _BloomTex : TEXUNIT0; uniform sampler2D _MainTex : TEXUNIT1; uniform sampler2D _VignetteBokehTex : TEXUNIT2;
struct Ent { float2 uv : TEXCOORD0; }; 
'''
G='''
half3 grade(half3 c) {
    c = saturate(c * (half)(_ColorGradingHSV.w * _ColorGradingGainContrast.w) + (half)(0.217637643 - 0.217637643 * _ColorGradingGainContrast.w));
    half l = saturate(dot(c, half3((half3)(float3(0.219999999, 0.707000017, 0.0710000023) / _ColorGradingBlackLevel.y))));
    half k = (half)(_ColorGradingBlackLevel.x * _ColorGradingBlackLevel.z); k = k - k * l;
    c += (c - c * c) * k;
    c = c * (half3)_ColorGradingGainContrast.xyz + (half3)(_ColorGradingLift.xyz * _ColorGradingGainContrast.xyz);
    %s
    return c;
}
'''
P1='c = pow(c, (half)(_ColorGradingBlackLevel.w * 2.0));'
P2='if (abs(_ColorGradingBlackLevel.w - 0.5) > 0.0005) c = pow(c, (half)(_ColorGradingBlackLevel.w * 2.0));'
P3='c = c;'
M='''
half4 main(Ent I) : COLOR0 {
    float2 uv = I.uv; float2 d = _BloomTex_TexelSize.xy * (_BloomParam.z * 0.5);
    half4 b = tex2D(_BloomTex, uv - d) + tex2D(_BloomTex, uv + d); float2 e = float2(d.x, -d.y); b += tex2D(_BloomTex, uv - e) + tex2D(_BloomTex, uv + e);
    half4 m = tex2D(_MainTex, uv); m += b * (half4)(_BloomParam.xxxx * _BloomColor * 0.25);
    float2 bk = (uv - _VignetteBokehCenter.xy) * float2(1.0, _VignetteBokehParams.x); half bb = saturate((half)(length(bk) * (2.0 / _VignetteBokehCenter.w) - _VignetteBokehCenter.z / _VignetteBokehCenter.w)) * (half)_VignetteBokehParams.z;
    m.rgb = lerp(m.rgb, (half3)tex2D(_VignetteBokehTex, uv).rgb, bb);
    half3 c = grade(m.rgb);
    half g = saturate((half)(uv.y / _VignetteParams.y + (0.5 - 0.5 / _VignetteParams.y)));
    float2 q = (uv - _VignetteCenter.xy) * float2(1.0, _VignetteParams.x); half v = saturate((half)(dot(q, q) * (2.0 / _VignetteCenter.w) - _VignetteCenter.z / _VignetteCenter.w));
    c = c * (lerp((half3)(_VignetteColor.xyz - 1.0), (half3)(_VignetteColor2.xyz - 1.0), g) * v + 1.0) + lerp((half3)_VignetteAdditiveColor.xyz, (half3)_VignetteAdditiveColor2.xyz, g) * v;
    return half4(c, m.a);
}
'''
if __name__=="__main__":
  for n,p in (('pow',P1),('se',P2),('sem',P3)): print(n,cyc(comp('cc',U+G%p+M,'-O3','-fastmath','-nofastint')),cyc(comp('cc',U+G%p+M,'-O4','-fastmath','-fastprecision')))
if __name__=="__main__": r=comp('cc',U+G%P2+M,'-O3','-fastmath','-nofastint'); print(r[:900])
B='''uniform float4 _BlurOffsets; uniform sampler2D _MainTex : TEXUNIT0; struct Ent { float2 uv : TEXCOORD0; };
half4 main(Ent I) : COLOR0 { half3 s = tex2D(_MainTex, I.uv).rgb;
%s
 return half4(s * 0.0625, 1.0); }'''
icb=[(0.545454562,0),(0.168554723,0.518758118),(-0.441282034,0.320610106),(-0.441281974,-0.320610195),(0.168554798,-0.518758118),(1,0),(0.809017003,0.587785244),(0.309016973,0.95105654),(-0.309017032,0.95105648),(-0.809017062,0.587785184),(-1,0),(-0.809016943,-0.587785363),(-0.309016645,-0.9510566),(0.309017122,-0.95105648),(0.809016943,-0.587785304)]
L='\n'.join('s += tex2D(_MainTex, I.uv + (float2)(_BlurOffsets.xy * float2(%r, %r))).rgb;'%(a,b) for a,b in icb)
if __name__=="__main__": r=comp('bl',B%L,'-O3','-fastmath','-nofastint'); print('blur',r[:700])
L4='\n'.join('{ float4 u = I.uv.xyxy + _BlurOffsets.xyxy * float4(%r, %r, %r, %r); s += tex2D(_MainTex, u.xy).rgb; s += tex2D(_MainTex, u.zw).rgb; }'%(icb[i]+icb[i+1]) for i in range(0,14,2))+'s += tex2D(_MainTex, I.uv + _BlurOffsets.xy * float2(%r, %r)).rgb;'%icb[14]
if __name__=="__main__": print("blur4",cyc(comp('bl',B%L4,'-O3','-fastmath','-nofastint')))
