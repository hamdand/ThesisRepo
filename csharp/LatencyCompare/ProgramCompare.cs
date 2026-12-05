// Controlled latency comparison: 20-feature vs 52-feature stacked pipeline in ONE process (Table 4.12).
// Both models are loaded once; timed blocks alternate in an A-B-B-A order so that any drift
// (CPU frequency, background load, power state) affects both models equally.
// Build & run:  dotnet run -c Release -- <folder with the .onnx and benchmark .csv files>   (laptop on charger, other apps closed)
// Change for the code repository: the model folder was a fixed local path in the thesis run; it is now the
// first command-line argument (default: the folder of the executable). Nothing else was changed.
using System.Diagnostics;
using System.Globalization;
using System.Runtime.InteropServices;
using Microsoft.ML.OnnxRuntime;
using Microsoft.ML.OnnxRuntime.Tensors;

string Dir = args.Length > 0 ? args[0] : AppContext.BaseDirectory;
var models = new[] {
    (Name: "20 features", Onnx: Path.Combine(Dir, "stacked_pipeline_ransomware_v2.onnx"), Csv: Path.Combine(Dir, "benchmark_samples.csv"),    F: 20),
    (Name: "52 features", Onnx: Path.Combine(Dir, "stacked_pipeline_ransomware_52.onnx"), Csv: Path.Combine(Dir, "benchmark_samples_52.csv"), F: 52),
};
const int WarmUp = 2_000, Reps = 10_000, Rounds = 5;   // each round = A B B A -> 10 blocks per model
int[] batchSizes = { 1, 256 };

Console.WriteLine($"OS: {RuntimeInformation.OSDescription} | {RuntimeInformation.FrameworkDescription} | {RuntimeInformation.ProcessArchitecture} | CPUs {Environment.ProcessorCount}");
Console.WriteLine($"ORT {typeof(InferenceSession).Assembly.GetName().Version} | Stopwatch {Stopwatch.Frequency:N0}/s high-res {Stopwatch.IsHighResolution}");
#if DEBUG
Console.WriteLine("!!! DEBUG build - re-run with: dotnet run -c Release");
#endif

var so = new SessionOptions { IntraOpNumThreads = 1, InterOpNumThreads = 1, GraphOptimizationLevel = GraphOptimizationLevel.ORT_ENABLE_ALL };
var sessions = new InferenceSession[2]; var X = new float[2][]; int[] nRows = new int[2];
for (int m = 0; m < 2; m++)
{
    var (name, onnx, csv, F) = models[m];
    var lines = File.ReadAllLines(csv).Skip(1).ToArray(); nRows[m] = lines.Length;
    X[m] = new float[lines.Length * F]; var exp = new float[lines.Length];
    for (int r = 0; r < lines.Length; r++)
    {
        var c = lines[r].Split(',');
        for (int f = 0; f < F; f++) X[m][r * F + f] = float.Parse(c[f], CultureInfo.InvariantCulture);
        exp[r] = float.Parse(c[F + 1], CultureInfo.InvariantCulture);
    }
    sessions[m] = new InferenceSession(onnx, so);
    string inName = sessions[m].InputMetadata.Keys.First();
    using var res = sessions[m].Run(new[] { NamedOnnxValue.CreateFromTensor(inName, new DenseTensor<float>(X[m], new[] { lines.Length, F })) });
    var p = res.First().AsTensor<float>(); double md = 0; int fl = 0;
    for (int r = 0; r < lines.Length; r++) { md = Math.Max(md, Math.Abs(p[r, 1] - exp[r])); if ((p[r, 1] >= .5f) != (exp[r] >= .5f)) fl++; }
    Console.WriteLine($"{name}: correctness max|C#-Python|={md:E2} flips={fl} {(md < 1e-4 && fl == 0 ? "OK" : "MISMATCH")}");
}

Console.WriteLine($"\nwarm-up={WarmUp}, reps per block={Reps}, rounds={Rounds} (A-B-B-A), threads=1\n");
Console.WriteLine($"{"model",-12} {"batch",5} {"mean ms",9} {"std",9} {"median",9} {"p95",9} {"p99",9} {"min",9} {"max",9} {"per-rec",9} {"blk-std",9}");
foreach (int batch in batchSizes)
{
    var inputs = new NamedOnnxValue[2][];
    for (int m = 0; m < 2; m++)
    {
        int F = models[m].F; var data = new float[batch * F];
        for (int b = 0; b < batch; b++) Array.Copy(X[m], (b % nRows[m]) * F, data, b * F, F);
        inputs[m] = new[] { NamedOnnxValue.CreateFromTensor(sessions[m].InputMetadata.Keys.First(), new DenseTensor<float>(data, new[] { batch, F })) };
        for (int i = 0; i < WarmUp; i++) using (sessions[m].Run(inputs[m])) { }
    }
    var all = new[] { new List<double>(), new List<double>() };
    var blk = new[] { new List<double>(), new List<double>() };
    for (int round = 0; round < Rounds; round++)
        foreach (int m in new[] { 0, 1, 1, 0 })
        {
            var t = new double[Reps];
            for (int i = 0; i < Reps; i++)
            {
                long t0 = Stopwatch.GetTimestamp();
                using (var res = sessions[m].Run(inputs[m])) { _ = res.First().AsTensor<float>()[0, 1]; }
                t[i] = Stopwatch.GetElapsedTime(t0).TotalMilliseconds;
            }
            all[m].AddRange(t); blk[m].Add(t.Average());
        }
    for (int m = 0; m < 2; m++)
    {
        var a = all[m]; a.Sort(); double mean = a.Average();
        double sd = Math.Sqrt(a.Sum(v => (v - mean) * (v - mean)) / (a.Count - 1));
        double P(double q) => a[(int)Math.Min(a.Count - 1, Math.Round(q * (a.Count - 1)))];
        double bm = blk[m].Average(); double bsd = Math.Sqrt(blk[m].Sum(v => (v - bm) * (v - bm)) / (blk[m].Count - 1));
        Console.WriteLine($"{models[m].Name,-12} {batch,5} {mean,9:F4} {sd,9:F4} {P(.5),9:F4} {P(.95),9:F4} {P(.99),9:F4} {a[0],9:F4} {a[^1],9:F4} {mean / batch,9:F5} {bsd,9:F5}");
    }
    Console.WriteLine("block means (ms): 20f=" + string.Join(" ", blk[0].Select(v => v.ToString("F4"))) + " | 52f=" + string.Join(" ", blk[1].Select(v => v.ToString("F4"))));
}
