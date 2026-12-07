// 실험 3: 평가용 옆모습 영상. 캐릭터를 v* 로 이동시키고, 같은 속도로 따라가는 옆 카메라로 찍는다.
// 바닥에 격자를 깔아 발이 바닥에 대해 미끄러지는지가 보이게 한다. 모든 동작에 같은 카메라 설정을 쓴다.
// Assets/Editor/ 에 넣고 실행한다 (화면 출력이 필요하므로 -nographics 를 쓰지 않는다):
//   Unity -batchmode -projectPath <프로젝트> -executeMethod FspsRender.Run -quit
// 입력  Assets/Fsps/clips.csv  clip_id,sweep_worst   ·  Assets/Fsps/Clips/*@<clip_id>.fbx  ·  Assets/Fsps/Char/<캐릭터>_fsps.fbx
// 출력  <프로젝트>/Render/<clip_id>/f_0000.jpg ...
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

public class FspsCharImport : AssetPostprocessor
{
    void OnPreprocessModel()
    {
        if (!assetPath.StartsWith("Assets/Fsps/Char/")) return;
        var mi = (ModelImporter)assetImporter;
        mi.animationType = ModelImporterAnimationType.Generic;
        mi.importAnimation = false;
    }
}

public static class FspsRender
{
    const int W = 640, HGT = 480;
    const float FLOOR = -0.5f;          // 판정 파일의 바닥 높이 (세 리그 모두 −0.50)
    const float CELL = 0.25f;           // 격자 한 칸 (유닛)

    static Transform Find(Transform t, string name)
    {
        if (t.name == name) return t;
        foreach (Transform c in t) { var r = Find(c, name); if (r != null) return r; }
        return null;
    }

    static Texture2D Checker()
    {
        var t = new Texture2D(2, 2, TextureFormat.RGB24, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Repeat };
        var a = new Color(0.78f, 0.78f, 0.78f); var b = new Color(0.55f, 0.55f, 0.55f);
        t.SetPixels(new[] { a, b, b, a }); t.Apply();
        return t;
    }

    public static void Run()
    {
        AssetDatabase.Refresh();
        var want = File.ReadAllLines("Assets/Fsps/clips.csv").Skip(1).Where(l => l.Trim().Length > 0)
            .Select(l => l.Split(',')).ToDictionary(c => c[0].Trim(), c => double.Parse(c[1], CultureInfo.InvariantCulture));

        var lightGo = new GameObject("light"); var light = lightGo.AddComponent<Light>();
        light.type = LightType.Directional; light.intensity = 0.8f; light.shadows = LightShadows.Soft;
        RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(0.38f, 0.38f, 0.38f);

        var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);          // 10 × 10 유닛
        ground.transform.localScale = new Vector3(20, 1, 20);                  // 200 × 200 유닛
        var gm = new Material(Shader.Find("Standard")); gm.mainTexture = Checker();
        gm.mainTextureScale = new Vector2(200f / (2 * CELL), 200f / (2 * CELL)); gm.SetFloat("_Glossiness", 0f);
        ground.GetComponent<Renderer>().sharedMaterial = gm;
        ground.transform.position = new Vector3(0, FLOOR, 0);

        var camGo = new GameObject("cam"); var cam = camGo.AddComponent<Camera>();
        cam.orthographic = false; cam.fieldOfView = 24f; cam.nearClipPlane = 0.1f; cam.farClipPlane = 80f;
        cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0.86f, 0.88f, 0.90f);
        var rt = new RenderTexture(W, HGT, 24) { antiAliasing = 4 }; cam.targetTexture = rt;
        var tex = new Texture2D(W, HGT, TextureFormat.RGB24, false);

        int i0 = 0, done = 0;
        int max = int.TryParse(System.Environment.GetEnvironmentVariable("FSPS_MAX"), out var mx) ? mx : 1000;    // 한 번 실행에 처리할 편수
        var sw = new System.Diagnostics.Stopwatch(); long tPose = 0, tBake = 0, tRender = 0, tSave = 0;
        foreach (var path in Directory.GetFiles("Assets/Fsps/Clips", "*.fbx").OrderBy(x => x))
        {
            string stem = Path.GetFileNameWithoutExtension(path);
            string ch = stem.Substring(0, stem.IndexOf('@')), id = stem.Substring(stem.IndexOf('@') + 1);
            if (!want.ContainsKey(id)) continue;
            string outDir = "Render/" + id;
            if (File.Exists(outDir + "/done.txt")) continue;
            if (done >= max) break;
            if (Directory.Exists(outDir)) Directory.Delete(outDir, true);
            Directory.CreateDirectory(outDir);
            var clip = AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().First(c => !c.name.StartsWith("__preview__"));
            var go = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Fsps/Char/" + ch + ".fbx"));
            // FBX 에 든 텍스처는 WebP 라 유니티가 읽지 못한다. PNG 로 바꿔 Assets/Fsps/Char/Tex/<캐릭터>.png 에 둔 것을 입힌다.
            var albedo = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Fsps/Char/Tex/" + ch + ".png");
            // 편집기 배치 실행에서는 스키닝이 화면에 반영되지 않는다. 프레임마다 메쉬를 구워 일반 메쉬로 그린다.
            var baked = new List<(SkinnedMeshRenderer, Mesh, GameObject)>();
            foreach (var smr in go.GetComponentsInChildren<SkinnedMeshRenderer>())
            {
                var mat = new Material(Shader.Find("Standard")); mat.color = Color.white; mat.mainTexture = albedo; mat.SetFloat("_Glossiness", 0.1f); mat.SetFloat("_Metallic", 0f);
                var bg = new GameObject("baked"); var mesh = new Mesh(); mesh.MarkDynamic();
                bg.AddComponent<MeshFilter>().sharedMesh = mesh; bg.AddComponent<MeshRenderer>().sharedMaterials = Enumerable.Repeat(mat, smr.sharedMaterials.Length).ToArray();
                if (done == 0) Debug.Log("FSPS mesh verts=" + smr.sharedMesh.vertexCount + " submeshes=" + smr.sharedMesh.subMeshCount);
                smr.forceRenderingOff = true; baked.Add((smr, mesh, bg));
            }
            // 클립 FBX 는 골격이 최상위이고 캐릭터 FBX 는 골격이 자식이라 경로가 다르다.
            // 클립 FBX 를 따로 띄워 표본을 뜨고, 이름이 같은 뼈의 로컬 변환을 캐릭터로 옮긴다.
            var driver = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(path));
            var pairs = new List<(Transform, Transform)>();
            foreach (var t in driver.GetComponentsInChildren<Transform>())
            {
                if (t == driver.transform) continue;
                var u = Find(go.transform, t.name);
                if (u != null) pairs.Add((t, u));
            }
            if (i0++ == 0) Debug.Log("FSPS bones matched " + pairs.Count + " of " + (driver.GetComponentsInChildren<Transform>().Length - 1));
            System.Action<float> pose = tt =>
            {
                clip.SampleAnimation(driver, tt);
                foreach (var (x, y) in pairs) { y.localPosition = x.localPosition; y.localRotation = x.localRotation; y.localScale = x.localScale; }
            };
            float fps = clip.frameRate; int n = Mathf.RoundToInt(clip.length * fps) + 1;
            var lf = Find(go.transform, "L_Foot"); var la = Find(go.transform, "L_Ankle");
            var rf = Find(go.transform, "R_Foot"); var ra = Find(go.transform, "R_Ankle");
            var head = Find(go.transform, "Head");

            // 전진 방향과 키 (FootSlipSweep 과 같은 정의)
            Vector2 fw = Vector2.zero; var hs = new List<float>();
            for (int i = 0; i < n; i++)
            {
                go.transform.position = Vector3.zero; pose(i / fps);
                Vector3 d = (lf.position - la.position) + (rf.position - ra.position); fw += new Vector2(d.x, d.z);
                hs.Add(head.position.y - Mathf.Min(la.position.y, ra.position.y));
            }
            fw.Normalize(); hs.Sort(); float H = hs[n / 2];
            Vector3 dir = new Vector3(fw.x, 0, fw.y);
            Vector3 side = Vector3.Cross(Vector3.up, dir);                     // 이 방향에서 보면 캐릭터가 화면 오른쪽으로 간다
            float speed = (float)(System.Math.Abs(want[id]) * H);
            lightGo.transform.rotation = Quaternion.LookRotation(-side * 0.6f + dir * 0.3f - Vector3.up);

            for (int i = 0; i < n; i++)
            {
                float t = i / fps;
                Vector3 root = dir * (speed * t);
                sw.Restart(); go.transform.position = root; pose(t); tPose += sw.ElapsedMilliseconds; sw.Restart();
                foreach (var (smr, mesh, bg) in baked)
                {
                    smr.BakeMesh(mesh, true);
                    bg.transform.SetPositionAndRotation(smr.transform.position, smr.transform.rotation); bg.transform.localScale = smr.transform.lossyScale;
                }
                tBake += sw.ElapsedMilliseconds; sw.Restart();
                Vector3 look = root + new Vector3(0, FLOOR + 0.62f, 0);
                camGo.transform.position = look + side * 4.2f + Vector3.up * 0.55f;      // 옆에서 조금 내려다본다 (바닥 격자가 보이게)
                camGo.transform.rotation = Quaternion.LookRotation(look - camGo.transform.position, Vector3.up);
                cam.Render();
                RenderTexture.active = rt; tex.ReadPixels(new Rect(0, 0, W, HGT), 0, 0); RenderTexture.active = null;
                tRender += sw.ElapsedMilliseconds; sw.Restart();
                File.WriteAllBytes(outDir + "/f_" + i.ToString("D4") + ".jpg", tex.EncodeToJPG(90)); tSave += sw.ElapsedMilliseconds;
            }
            Object.DestroyImmediate(go); Object.DestroyImmediate(driver); foreach (var b in baked) { Object.DestroyImmediate(b.Item2); Object.DestroyImmediate(b.Item3); }
            File.WriteAllText(outDir + "/done.txt", n.ToString()); done++;
            Debug.Log("FSPS rendered " + id + " speed=" + speed.ToString("F4", CultureInfo.InvariantCulture));
        }
        Debug.Log("FSPS render done clips=" + done + " ms pose=" + tPose + " bake=" + tBake + " render=" + tRender + " save=" + tSave);
    }
}
