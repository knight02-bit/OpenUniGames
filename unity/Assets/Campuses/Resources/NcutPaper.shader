Shader "Foldbook/NcutPaper"
{
    Properties
    {
        _Color ("Pigment", Color) = (1,1,1,1)
        _MainTex ("Warp and weft", 2D) = "gray" {}
        _Grain ("Fibre relief", Float) = .13
        _Roughness ("Absorption", Float) = .86
        _Transmit ("Backlighting", Float) = .04
        _Brass ("Burnished ridges", Float) = 0
        _Glow ("Light at night", Float) = 0
        _Opacity ("Opacity", Float) = 1
        _Distortion ("Fold displacement", Float) = .68
        _Water ("Water folds", Float) = 0
        _Wind ("Loose leaves", Float) = 0
        _Mask ("Open in front of the reader", Float) = 1
        _Courses ("Brick, granite, grass, road", 2D) = "gray" {}
        _Skyline ("Window paper", 2D) = "black" {}
        _Hall ("Architecture", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        Cull Off
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex printVertex
            #pragma fragment printPaper
            #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            #include "../../Resources/Pulp.cginc"

            sampler2D _Courses, _Skyline;
            half _Hall;

            // Pigment is constant per triangle. Resolve the stock once per
            // vertex, keeping the original fibre UV, position and shadow pass.
            Page printVertex(appdata_full v, out float3 stamp : TEXCOORD6)
            {
                Page p=vert(v);
                float3 c=round(v.color.rgb*255);
                float3 n=p.normal;
                float2 wall=float2(dot(p.world.xz,float2(n.z,-n.x)),p.world.y);
                bool upright=abs(n.y)<.12;
                float2 uv=upright ? wall : p.world.xz;
                stamp=0;
                if (_Hall>.5)
                {
                    bool glass=c.b-c.r>=31 && c.g-c.r>=25 && c.g>=67 && c.b<=158;
                    bool smoked=all(c==float3(35,55,75)) || (_Hall==3 && all(c==float3(37,56,69)));
                    bool brick=c.r>c.g+10 && c.g>c.b+6 && c.r<204;
                    if (upright && (glass || smoked))
                    {
                        float2 across=float2(n.z,-n.x);
                        float3 view=normalize(_WorldSpaceCameraPos-p.world);
                        // The printed skyline shifts behind the original mullions.
                        float2 pane=float2(wall.x/16+.105*dot(view.xz,across),
                            .46+.19*p.world.y/(3+abs(p.world.y))-.39*view.y);
                        stamp=float3(pane,1);
                    }
                    else if (_Hall==2 && abs(c.r-c.b)<42) stamp=float3(uv*.7,6);
                    else if ((upright && brick) || (abs(n.y)>.35 && c.b>c.r))
                        stamp=float3(uv/float2(2.88,1.44),2);
                    else if (c.r>120 && c.g>99 && abs(c.g-c.b)<48)
                        stamp=float3(uv/float2(4.8,2.4),3);
                }
                else if (abs(n.y)>.93)
                {
                    if (c.g>c.r+5 && c.r>c.b+18) stamp=float3(uv/5.6,4);
                    else if (c.r>102 && c.r<172 && abs(c.r-c.b)<18) stamp=float3(uv/5.6,5);
                    else if (c.r>=171 && c.b>125 && c.r>c.b+12 && c.g>150 && c.r<245)
                        stamp=float3(uv/3.6,3);
                    else if (all(c==float3(88,152,166)) || all(c==float3(98,142,136)))
                        stamp=float3(uv/float2(4.8,1.2),7);
                }
                return p;
            }

            fixed4 printPaper(Page p, float3 stamp : TEXCOORD6, fixed side : VFACE) : SV_Target
            {
                // Explicit gradients keep mip filtering valid at material boundaries.
                float2 dx=ddx(stamp.xy), dy=ddy(stamp.xy);
                half kind=round(stamp.z);
                UNITY_BRANCH
                if (kind==1)
                {
                    half3 sky=tex2Dgrad(_Skyline,stamp.xy,dx,dy).rgb;
                    half dusk=saturate(_Evening);
                    half lamp=smoothstep(.56,.81,sky.r)*dusk;
                    p.dye.rgb=lerp(p.dye.rgb,sky*(1-.55*dusk),.44);
                    p.dye.rgb+=lamp*half3(.39,.22,.065);
                }
                else if (kind>1)
                {
                    half4 ink=tex2Dgrad(_Courses,stamp.xy,dx,dy)-.5;
                    if (kind==2) p.dye.rgb*=1+ink.r*.68;                   // brick, tiles
                    else if (kind==3) p.dye.rgb*=1+ink.g*.68;              // stone courses
                    else if (kind==4) p.dye.rgb+=ink.b*half3(.36,.29,.07); // meadow
                    else if (kind==5) p.dye.rgb+=ink.a*half3(.37,.32,.26); // asphalt
                    else if (kind==6) p.dye.rgb+=ink.a*.18;                // uncut granite
                    else p.dye.rgb+=ink.b*half3(.37,.36,.29);             // pond flecks
                }
                return frag(p,side);
            }
            ENDCG
        }
        UsePass "Foldbook/Fibres/CAST"
    }
}
