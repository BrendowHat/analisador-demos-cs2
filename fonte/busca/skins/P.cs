using ValveResourceFormat;using ValveResourceFormat.ResourceTypes;using SkiaSharp;
if(args[0]=="glb"){Gl.Run(args[1]);return;}
if(args[0]=="sh"){Sh.Run(args[1],args[2],args.Length>3?args[3]:"");return;}
var L=File.ReadAllLines(args[1]).Where(l=>l.Length>0).Select(l=>l.Split('\t')).ToArray();int maxs=args.Length>2?int.Parse(args[2]):99999;int bad=0;
Parallel.ForEach(L,new ParallelOptions{MaxDegreeOfParallelism=4},q=>{try{
 using var r=new Resource();r.Read(q[0]);Directory.CreateDirectory(Path.GetDirectoryName(q[1]));
 if(args[0]=="kv"){File.WriteAllText(q[1],r.DataBlock.ToString());return;}
 if(args[0]=="blk"){var w=new StringWriter();foreach(var b in r.Blocks){w.WriteLine("=== "+b.Type);try{w.WriteLine(b.ToString());}catch(Exception e){w.WriteLine(e.Message);}}File.WriteAllText(q[1],w.ToString());return;}
 var t=(Texture)r.DataBlock;uint mip=0;while(Math.Max(t.Width>>(int)mip,t.Height>>(int)mip)>maxs&&mip+1<t.NumMipLevels)mip++;
 if(args[0]=="raw"){using var b3=t.GenerateBitmap(mipLevel:mip);var sp=System.Runtime.InteropServices.MemoryMarshal.Cast<byte,float>(b3.GetPixelSpan());var o=new byte[sp.Length*2];for(int i=0;i<sp.Length;i++)BitConverter.TryWriteBytes(o.AsSpan(i*2),(Half)sp[i]);File.WriteAllBytes(q[1],o);return;}
 using var b2=args[0]=="cru"?t.GenerateBitmap(mipLevel:mip,decodeFlags:ValveResourceFormat.TextureDecoders.TextureCodec.None):t.GenerateBitmap(mipLevel:mip);using var im=SKImage.FromBitmap(b2);using var d=im.Encode(SKEncodedImageFormat.Png,100);using var f=File.Create(q[1]);d.SaveTo(f);
 lock(L)Console.WriteLine($"{q[1]}\t{t.Width}x{t.Height}\t{t.Format}\t{b2.ColorType}\t{b2.AlphaType}\t{t.Flags}");
}catch(Exception e){Interlocked.Increment(ref bad);Console.WriteLine("ERRO "+q[0]+" "+e.Message);}});
Console.WriteLine("erros "+bad);
