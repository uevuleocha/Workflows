enum Choice { First = 7, Second }
[Parameter("IsCrypto", DefaultValue = true)]
public bool IsCrypto { get; set; }
[Parameter("IsSynthetic", DefaultValue = false)]
public bool IsSynthetic { get; set; }
[Parameter("TS_AssetClassName", DefaultValue = "CRYPTO")]
public string TS_AssetClassName { get; set; }
[Parameter("TS_AssetClassSymbols", DefaultValue = "BTCUSD,ETHUSD")]
public string TS_AssetClassSymbols { get; set; }
[Parameter("DEBUGGING", DefaultValue = true)]
public bool DEBUGGING { get; set; }
[Parameter("Lookback", DefaultValue = 5)]
public int Lookback { get; set; }
[Parameter("Scale", DefaultValue = 0.25)]
public double Scale { get; set; }
[Parameter("OutputDirectory", DefaultValue = @"C:\Fake Directory")]
public string OutputDirectory { get; set; }
[Parameter("StateFolderName", DefaultValue = "Commander")]
public string StateFolderName { get; set; }
[Parameter("Filter", DefaultValue = Choice.Second)]
public Choice Filter { get; set; }