// 실험 2: 유니티에서 이동 속도를 바꿔 가며 접지 발의 세계 좌표계 수평 속도를 잰다.
// Assets/Editor/ 에 넣고 배치 모드로 실행한다:
//   Unity -batchmode -projectPath <프로젝트> -executeMethod FootSlipSweep.Run -quit
// 입력  Assets/Fsps/clips.csv            clip_id,sweep_worst
//       Assets/Fsps/Clips/*@<clip_id>.fbx  골격과 동작만 든 FBX
//       Assets/Fsps/Contacts/<clip_id>.json  exp2/dump_contacts.py 가 낸 접지 프레임 (없으면 같은 규칙으로 계산하고 표시)
// 출력  Assets/Fsps/exp2_unity.csv
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;

public class FspsImport : AssetPostprocessor
{
    void OnPreprocessModel()
    {
        if (!assetPath.StartsWith("Assets/Fsps/Clips/")) return;
        var mi = (ModelImporter)assetImporter;
        mi.animationType = ModelImporterAnimationType.Generic;
        mi.importAnimation = true;
        mi.animationCompression = ModelImporterAnimationCompression.Off;
        mi.resampleCurves = true;
    }
}

public static class FootSlipSweep
{
    static readonly float[] K = { 0f, 0.5f, 0.75f, 1f, 1.25f, 1.5f };
    static readonly string[] BONES = { "Pelvis", "L_Ankle", "R_Ankle", "L_Foot", "R_Foot", "Head" };

    [Serializable] class Contacts { public float fps; public int frames; public float H; public float sweep_L; public float sweep_R; public int[] contact_L; public int[] contact_R; }

    static string F(double v, int d) { return v.ToString("F" + d, CultureInfo.InvariantCulture); }

    static double Median(List<double> v)
    {
        var s = v.OrderBy(x => x).ToList();
        int n = s.Count;
        return n == 0 ? double.NaN : (n % 2 == 1 ? s[n / 2] : 0.5 * (s[n / 2 - 1] + s[n / 2]));
    }

    static double Percentile(double[] v, double p)          // numpy 기본(선형 보간)과 같다
    {
        var s = v.OrderBy(x => x).ToArray();
        double h = (s.Length - 1) * p / 100.0;
        int lo = (int)Math.Floor(h), hi = Math.Min(lo + 1, s.Length - 1);
        return s[lo] + (h - lo) * (s[hi] - s[lo]);
    }

    static Transform Find(Transform t, string name)
    {
        if (t.name == name) return t;
        foreach (Transform c in t) { var r = Find(c, name); if (r != null) return r; }
        return null;
    }

    // 프레임마다 뼈 위치(세계 좌표). 루트를 dir * speed * t 로 옮긴 뒤 표본을 뜬다.
    static Dictionary<string, Vector3[]> Sample(GameObject go, AnimationClip clip, Dictionary<string, Transform> tf, int n, float fps, Vector3 dir, float speed)
    {
        var P = BONES.ToDictionary(b => b, b => new Vector3[n]);
        for (int i = 0; i < n; i++)
        {
            float t = i / fps;
            go.transform.position = dir * (speed * t);
            clip.SampleAnimation(go, t);
            foreach (var b in BONES) P[b][i] = tf[b].position;
        }
        return P;
    }

    static Vector2[] Vel(Vector3[] p, float fps)             // numpy.gradient 와 같은 차분, 수평(x, z) 성분
    {
        int n = p.Length; var v = new Vector2[n];
        for (int i = 0; i < n; i++)
        {
            int a = Math.Max(i - 1, 0), b = Math.Min(i + 1, n - 1);
            Vector3 d = (p[b] - p[a]) / (b - a) * fps;
            v[i] = new Vector2(d.x, d.z);
        }
        return v;
    }

    public static void Run()
    {
        AssetDatabase.Refresh();
        var want = File.ReadAllLines("Assets/Fsps/clips.csv").Skip(1).Where(l => l.Trim().Length > 0)
            .Select(l => l.Split(',')).ToDictionary(c => c[0].Trim(), c => double.Parse(c[1], CultureInfo.InvariantCulture));
        var sb = new StringBuilder();
        sb.AppendLine("clip_id,sweep_worst,frames,fps,H_unity,vstar,fw_angle_deg,unity_sweep_L,unity_sweep_R,contact_source,k,speed,foot,n_contact,slip_median,slip_median_H,along_median_H");
        foreach (var path in Directory.GetFiles("Assets/Fsps/Clips", "*.fbx").OrderBy(x => x))
        {
            string id = Path.GetFileNameWithoutExtension(path); id = id.Substring(id.IndexOf('@') + 1);
            if (!want.ContainsKey(id)) continue;
            var clip = AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>().First(c => !c.name.StartsWith("__preview__"));
            var go = UnityEngine.Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(path));
            var tf = BONES.ToDictionary(b => b, b => Find(go.transform, b));
            if (tf.Values.Any(t => t == null)) { Debug.LogError("FSPS missing bone " + id); continue; }
            float fps = clip.frameRate;
            int n = Mathf.RoundToInt(clip.length * fps) + 1;

            var P = Sample(go, clip, tf, n, fps, Vector3.zero, 0f);
            // 키, 전진 방향 (gate_g4.py 와 같은 정의. Blender 의 Z 가 유니티의 Y)
            double H = Median(Enumerable.Range(0, n).Select(i => (double)(P["Head"][i].y - Mathf.Min(P["L_Ankle"][i].y, P["R_Ankle"][i].y))).ToList());
            Vector2 fw = Vector2.zero;
            for (int i = 0; i < n; i++) foreach (var s in new[] { "L", "R" })
                { Vector3 d = P[s + "_Foot"][i] - P[s + "_Ankle"][i]; fw += new Vector2(d.x, d.z); }
            fw.Normalize();
            Vector3 dir = new Vector3(fw.x, 0, fw.y);
            float ang = Vector3.SignedAngle(go.transform.forward, dir, Vector3.up);

            // 접지 프레임
            var contact = new Dictionary<string, int[]>();
            string src = "unity_rule";
            string cj = "Assets/Fsps/Contacts/" + id + ".json";
            if (File.Exists(cj))
            {
                var c = JsonUtility.FromJson<Contacts>(File.ReadAllText(cj));
                if (c.frames != n) Debug.LogError("FSPS frame count differs " + id + " blender " + c.frames + " unity " + n);
                contact["L"] = c.contact_L; contact["R"] = c.contact_R; src = "blender_export";
            }
            else
            {
                int skip = Mathf.RoundToInt(fps);
                foreach (var s in new[] { "L", "R" })
                {
                    var z = Enumerable.Range(0, n).Select(i => (double)Mathf.Min(P[s + "_Ankle"][i].y, P[s + "_Foot"][i].y)).ToArray();
                    double th = Percentile(z, 5) + 0.03 * H;
                    contact[s] = Enumerable.Range(0, n).Where(i => i >= skip && z[i] < th).ToArray();
                }
            }

            // 대조용: 유니티에서 다시 계산한 발 쓸기 속도
            var pel = Vel(P["Pelvis"], fps);
            var usw = new Dictionary<string, double>();
            foreach (var s in new[] { "L", "R" })
            {
                var v = Vel(P[s + "_Foot"], fps);
                usw[s] = Median(contact[s].Where(i => i < n).Select(i => (double)Vector2.Dot(v[i] - pel[i], fw)).ToList()) / H;
            }

            double vstar = Math.Abs(want[id]) * H;
            foreach (float k in K)
            {
                float speed = (float)(k * vstar);
                var Q = Sample(go, clip, tf, n, fps, dir, speed);
                foreach (var s in new[] { "L", "R" })
                {
                    var v = Vel(Q[s + "_Foot"], fps);
                    var idx = contact[s].Where(i => i < n).ToList();
                    double slip = Median(idx.Select(i => (double)v[i].magnitude).ToList());
                    double along = Median(idx.Select(i => (double)Vector2.Dot(v[i], fw)).ToList());
                    sb.AppendLine(string.Join(",", id, F(want[id], 3), n.ToString(), F(fps, 2), F(H, 4), F(vstar, 4), F(ang, 1), F(usw["L"], 3), F(usw["R"], 3), src,
                        F(k, 2), F(speed, 4), s, idx.Count.ToString(), F(slip, 4), F(slip / H, 4), F(along / H, 4)));
                }
            }
            UnityEngine.Object.DestroyImmediate(go);
            Debug.Log("FSPS done " + id + " H=" + F(H, 4) + " vstar=" + F(vstar, 4) + " contact=" + src);
        }
        File.WriteAllText("Assets/Fsps/exp2_unity.csv", sb.ToString());
        Debug.Log("FSPS wrote Assets/Fsps/exp2_unity.csv");
    }
}
