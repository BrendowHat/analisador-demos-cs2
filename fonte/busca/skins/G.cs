using ValveResourceFormat;using ValveResourceFormat.IO;using ValveResourceFormat.CompiledShader;
class Dir:IFileLoader{const string R="/root/w/gx/";
 public Resource LoadFile(string f){var p=R+f;if(!File.Exists(p))return null;var r=new Resource{FileName=f};r.Read(p);return r;}
 public Resource LoadFileCompiled(string f)=>LoadFile(f.EndsWith("_c")?f:f+"_c");
 public ShaderCollection LoadShader(string s)=>null;
 public Stream GetFileStream(string f)=>File.Exists(R+f)?File.OpenRead(R+f):null;}
static class Gl{public static void Run(string lista){foreach(var l in File.ReadAllLines(lista)){var q=l.Split('\t');try{var d=new Dir();using var r=d.LoadFile(q[0]);Directory.CreateDirectory(Path.GetDirectoryName(q[1]));
 var e=new GltfModelExporter(d){ExportMaterials=false,ExportAnimations=true,ExportExtras=true,ProgressReporter=new Progress<string>(_=>{})};e.Export(r,q[1],default);Console.WriteLine(q[1]+" "+new FileInfo(q[1]).Length);}catch(Exception x){Console.WriteLine("ERRO "+q[0]+" "+x.Message+x.StackTrace?.Split('\n')[0]);}}}}
