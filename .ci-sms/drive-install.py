import os,sys,pexpect,subprocess
assert os.environ.get('GITHUB_ACTIONS') == 'true'
c=pexpect.spawn('/opi/bin/opi', ['socialmediascraper-mcp'], cwd='/opi',
                encoding='utf-8', timeout=600, logfile=sys.stdout)
c.expect_exact('converted to a locally built UNSIGNED RPM? (y/N)')
c.sendline('y')
c.expect(pexpect.EOF)
c.close()
assert c.exitstatus == 0, ('OPI native CLI exit',c.exitstatus,c.signalstatus)
subprocess.run(['rpm','-q','socialmediascraper-mcp'],check=True)
print('OPI_NATIVE_EXPLICIT_CONFIRM_LOCAL_RPM_INSTALL_OK',flush=True)
