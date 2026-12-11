
public enum Switch { Off=2, On }
[Parameter("Schedule", DefaultValue = true)] public bool IsCrypto { get; set; }
[Parameter("Synthetic", DefaultValue = true)] public bool IsSynthetic { get; set; }
[Parameter("Class", DefaultValue = "SYNTHETICS")] public string TS_AssetClassName { get; set; }
[Parameter("Fore(x), test", DefaultValue = "")] public string ForexSymbols { get; set; }
[Parameter("Crypto symbols", DefaultValue = "Step Index 500")] public string CryptoSymbols { get; set; }
[Parameter("Debug", DefaultValue = true)] public bool DEBUGGING { get; set; }
[Parameter("Mode", DefaultValue = Switch.On)] public Switch Mode { get; set; }
[Parameter("Dir", DefaultValue = @"X:\local")] public string DataDir { get; set; }
// [Parameter("Commented")] public bool Fake { get; set; }
