"""Actual OpenSUSE RPM lifecycle and unchanged private runtime, cloud container only."""
import pathlib,os,subprocess,json,hashlib,stat,tempfile,re,platform,gzip
HERE=pathlib.Path(__file__).resolve().parent
M=json.loads((HERE/'manifest.json').read_text());D=json.loads((HERE/'debian-proof.json').read_text())
P=pathlib.Path('/usr/lib/socialmediascraper-mcp');DOC=pathlib.Path('/usr/share/doc/socialmediascraper-mcp');BIN=pathlib.Path('/usr/bin/socialmediascraper-mcp')
checks=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def doc_bytes(name):
 p=DOC/name
 if p.is_file():return p.read_bytes()
 z=DOC/(name+'.gz')
 if z.is_file():return gzip.decompress(z.read_bytes())
 raise AssertionError('Required bundled license is not installed: '+name)
def check(n,v):
 if not v:raise AssertionError(n)
 checks.append(n);print('OPI_NATIVE_CHECK '+n,flush=True)
assert os.geteuid()==0 and os.environ.get('GITHUB_ACTIONS')=='true','Disposable cloud test only'
check('real OpenSUSE distribution',platform.freedesktop_os_release().get('ID') in ['opensuse-tumbleweed','opensuse-leap'])
print('OPI_NATIVE_OS '+json.dumps(platform.freedesktop_os_release(),sort_keys=True),flush=True)
check('actual x86_64 RPM package installed',subprocess.check_output(['rpm','-q','--qf','%{NAME} %{VERSION} %{ARCH}',M['packageName']],text=True)=='socialmediascraper-mcp 0.1.1 x86_64')
check('RPM file verification clean',subprocess.run(['rpm','-V',M['packageName']],text=True,capture_output=True).returncode==0)
check('private Node binary and full bundled notices unchanged',sha(P/'runtime/node')==D['embeddedNodeSha256'] and hashlib.sha256(doc_bytes('Node-LICENSE')).hexdigest()==D['nodeLicenseSha256'])
check('original Node version',subprocess.check_output([str(P/'runtime/node'),'--version'],text=True).strip()==M['nodeVersion'])
c=M['bundle']
for n,h in {**c['original13Hashes'],**c['extraHashes']}.items():
 check('unchanged original payload '+n,sha(P/'app'/n)==h)
for n,(v,lic) in c['dependencies'].items():
 dep=P/'app/node_modules'/n;j=json.loads((dep/'package.json').read_text())
 check('dependency version/license '+n,(j['version'],j['license'])==(v,lic) and any(x.is_file() and x.stat().st_size and re.match('licen[cs]e',x.name,re.I) for x in dep.iterdir()))
check('no setuid/setgid application files',all(not(f.stat().st_mode & (stat.S_ISUID|stat.S_ISGID)) for f in P.rglob('*')))
required=subprocess.check_output(['rpm','-q','--requires',M['packageName']],text=True)
print('OPI_RPM_AUTOMATIC_ELF_REQUIREMENTS\n'+required,flush=True)
check('bundled runtime does not require global Node',not any('nodejs' in s or '/usr/bin/node' in s for s in required.splitlines()))
check('no external network interface',set(l.split(':',1)[0].strip() for l in pathlib.Path('/proc/net/dev').read_text().splitlines()[2:])=={'lo'})
subprocess.run(['useradd','-M','-u','1001','sms-ci'],check=True)
with tempfile.TemporaryDirectory() as empty:
 env=['runuser','-u','sms-ci','--','env','-i','PATH='+empty,'LANG=C.UTF-8','SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=false','SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=0']
 uid=int(subprocess.check_output(env+[str(P/'runtime/node'),'-p','process.getuid()'],text=True))
 check('actual nonroot MCP child',uid==1001)
 run=subprocess.run(env+[str(P/'runtime/node'),str(P/'app/smoke.cjs'),str(BIN)],text=True,capture_output=True,timeout=90)
 if run.returncode:print(run.stderr[-6000:],flush=True)
 check('actual original18 stdio assertions',run.returncode==0 and 'HOMEBREW_MCP_PREVIEW_OK checks=18' in run.stdout)
 print(run.stdout,flush=True)
check('preserved provider homepage in installed original app README','https://socialmediascraper.org/' in (P/'app/README.md').read_text())
check('full component notices retained',len(doc_bytes('copyright'))>1000 and len(doc_bytes('Node-LICENSE'))>10000)
sentinel=pathlib.Path('/tmp/socialmediascraper-unrelated-sentinel');sentinel.write_text('unrelated synthetic file')
subprocess.run(['rpm','-e',M['packageName']],check=True)
check('native RPM package removed',subprocess.run(['rpm','-q',M['packageName']],capture_output=True).returncode!=0)
check('owned wrapper runtime app and docs removed',not BIN.exists() and not P.exists() and not DOC.exists())
check('unrelated synthetic file preserved',sentinel.read_text()=='unrelated synthetic file')
print('OPI_RPM_NATIVE_VERIFIED '+json.dumps({'checkpointCount':len(checks),'originalMcpAssertions':18,'sameOriginal18NotAdditionalUniqueChecks':True,'nodeVersion':M['nodeVersion'],'host':platform.freedesktop_os_release(),'actualNonrootUid':uid,'networkInterfaceOnlyLoopback':True,'noGlobalNodeRequired':True,'paidCalls':0,'providerCalls':0,'modelCalls':0,'upstreamAccepted':False,'sourceIsTestBranchOnly':True},sort_keys=True),flush=True)
