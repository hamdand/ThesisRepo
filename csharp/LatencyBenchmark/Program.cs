// Thesis inference-latency benchmark (ransomware-vs-benign stacked pipeline, ONNX Runtime)
// Build & run:  dotnet run -c Release
// Files needed next to the executable (or adjust paths):
//   stacked_pipeline_ransomware_v2.onnx
//   benchmark_samples.csv   (20 feature columns, then label, expected_p_ransomware)
using System.Diagnostics;
using System.Globalization;
using System.Runtime.InteropServices;
using Microsoft.ML.OnnxRuntime;
using Microsoft.ML.OnnxRuntime.Tensors;

const string ModelPath = "stacked_pipeline_ransomware_v2.onnx";
const string SamplesPath = "benchmark_samples.csv";
const int Features = 20;
const int WarmUp = 1_000;      // warm-up runs per batch size (excluded from timing)
const int Reps = 10_000;       // timed runs per repetition block
const int Blocks = 5;          // independent repetition blocks -> run-to-run variability
int[] batchSizes = { 1, 32, 256 };

// ---------- environment ----------
Console.WriteLine("=== Environment ===");
Console.WriteLine($"OS:                 {RuntimeInformation.OSDescription}");
Console.WriteLine($".NET runtime:       {RuntimeInformation.FrameworkDescription}");
Console.WriteLine($"Process arch:       {RuntimeInformation.ProcessArchitecture}");
Console.WriteLine($"Logical processors: {Environment.ProcessorCount}");
Console.WriteLine($"ORT assembly:       {typeof(InferenceSession).Assembly.GetName().Version}");
Console.WriteLine($"Stopwatch freq:     {Stopwatch.Frequency:N0} ticks/s (high-res: {Stopwatch.IsHighResolution})");
#if DEBUG
Console.WriteLine("!!! WARNING: DEBUG build. Re-run with: dotnet run -c Release");
#else
Console.WriteLine("Build:              Release");
#endif

// ---------- load real samples ----------
var lines = File.ReadAllLines(SamplesPath).Skip(1).ToArray();
int n = lines.Length;
var X = new float[n * Features];
var expected = new float[n];
for (int r = 0; r < n; r++)
{
    var c = lines[r].Split(',');
    for (int f = 0; f < Features; f++) X[r * Features + f] = float.Parse(c[f], CultureInfo.InvariantCulture);
    expected[r] = float.Parse(c[Features + 1], CultureInfo.InvariantCulture);
}

using var so = new SessionOptions
{
    IntraOpNumThreads = 1,
    InterOpNumThreads = 1,
    GraphOptimizationLevel = GraphOptimizationLevel.ORT_ENABLE_ALL
};
using var session = new InferenceSession(ModelPath, so);
string inName = session.InputMetadata.Keys.First();

// ---------- correctness check against Python reference ----------
{
    var t = new DenseTensor<float>(X, new[] { n, Features });
    using var res = session.Run(new[] { NamedOnnxValue.CreateFromTensor(inName, t) });
    var p = res.First().AsTensor<float>();
    double maxDiff = 0; int flips = 0;
    for (int r = 0; r < n; r++)
    {
        maxDiff = Math.Max(maxDiff, Math.Abs(p[r, 1] - expected[r]));
        if ((p[r, 1] >= 0.5f) != (expected[r] >= 0.5f)) flips++;
    }
    Console.WriteLine($"\n=== Correctness on {n} real samples ===");
    Console.WriteLine($"max |C# - Python| = {maxDiff:E2}   label flips = {flips}   {(maxDiff < 1e-4 && flips == 0 ? "OK" : "MISMATCH - check feature order")}");
}

Console.WriteLine($"\nSettings: intra-op threads=1, warm-up={WarmUp}, reps per block={Reps}, blocks={Blocks}");
Console.WriteLine("Times are per Run() call; per-sample = per-call / batch size.\n");
Console.WriteLine($"{"batch",5} {"mean ms",10} {"std ms",10} {"median",10} {"p95",10} {"p99",10} {"min",10} {"max",10} {"per-sample ms",14} {"block-mean std",15}");

foreach (int batch in batchSizes)
{
    // build a batch by cycling through the real samples
    var data = new float[batch * Features];
    for (int b = 0; b < batch; b++) Array.Copy(X, (b % n) * Features, data, b * Features, Features);
    var inputs = new[] { NamedOnnxValue.CreateFromTensor(inName, new DenseTensor<float>(data, new[] { batch, Features })) };

    for (int i = 0; i < WarmUp; i++) using (session.Run(inputs)) { }

    var all = new List<double>(Blocks * Reps);
    var blockMeans = new List<double>();
    for (int blk = 0; blk < Blocks; blk++)
    {
        var times = new double[Reps];
        for (int i = 0; i < Reps; i++)
        {
            long t0 = Stopwatch.GetTimestamp();
            using (var res = session.Run(inputs)) { _ = res.First().AsTensor<float>()[0, 1]; }
            times[i] = Stopwatch.GetElapsedTime(t0).TotalMilliseconds;
        }
        all.AddRange(times);
        blockMeans.Add(times.Average());
    }

    all.Sort();
    double mean = all.Average();
    double std = Math.Sqrt(all.Sum(v => (v - mean) * (v - mean)) / (all.Count - 1));
    double Pct(double q) => all[(int)Math.Min(all.Count - 1, Math.Round(q * (all.Count - 1)))];
    double bm = blockMeans.Average();
    double bstd = Math.Sqrt(blockMeans.Sum(v => (v - bm) * (v - bm)) / (blockMeans.Count - 1));

    Console.WriteLine($"{batch,5} {mean,10:F4} {std,10:F4} {Pct(0.5),10:F4} {Pct(0.95),10:F4} {Pct(0.99),10:F4} {all[0],10:F4} {all[^1],10:F4} {mean / batch,14:F5} {bstd,15:F5}");
}
