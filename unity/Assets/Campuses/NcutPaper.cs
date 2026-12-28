using System.Collections.Generic;
using UnityEngine;

// Scene-local copies only. Keep the two original paper stocks, all mesh
// references and the transparent glass intact for the camera and the album.
internal sealed class NcutPaper
{
    readonly Dictionary<(Material,int),Material> prints=new();

    internal NcutPaper(PaperModel halls, PaperModel gardens)
    {
        var shader=Resources.Load<Shader>("NcutPaper");
        if (!shader || !shader.isSupported) return;
        var courses=Resources.Load<Texture2D>("NcutCourses");
        var skyline=Resources.Load<Texture2D>("NcutSkyline");
        Bind(halls,true);
        Bind(gardens,false);

        void Bind(PaperModel model, bool building)
        {
            foreach (var part in model.Parts)
            {
                if (!part.TryGetComponent<MeshRenderer>(out var renderer)) continue;
                var stock=renderer.sharedMaterial;
                if (!stock || (stock.name!="Card" && stock.name!="Kraft")) continue;
                // The gate boulder is one stone. Hui uses the same ink
                // for its smoked entrance glass as other buildings' trim.
                int stockId=!building?0:part.name switch { "Gate"=>2, "Hui"=>3, _=>1 };
                var key=(stock,stockId);
                if (!prints.TryGetValue(key,out var print))
                {
                    print=new Material(stock) { shader=shader, name="Ncut "+stock.name };
                    print.SetTexture("_Courses",courses);
                    print.SetTexture("_Skyline",skyline);
                    print.SetFloat("_Hall",stockId);
                    prints.Add(key,print);
                }
                renderer.sharedMaterial=print;
            }
        }
    }

    internal void Dispose()
    {
        foreach (var print in prints.Values) Object.Destroy(print);
    }
}
