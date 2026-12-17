"""Check public HTTP links once, grouping by host. Never follow a redirect automatically."""
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from urllib.parse import urlsplit
import subprocess, socket, ipaddress, json, time
from pathlib import Path

def probe(url):
    p = urlsplit(url)
    try:
        if p.scheme not in ('http','https') or not p.hostname or p.username or p.password or p.port:
            return 'manual review'
        addresses = socket.getaddrinfo(p.hostname, 443, socket.AF_INET)
        if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
            return 'DNS review'
        addr = addresses[0][4][0]
        port = 443 if p.scheme == 'https' else 80
        args = ['curl','-q','--globoff','--silent','--max-time','12','--connect-timeout','6',
                '--resolve',f'{p.hostname}:{port}:{addr}','--max-filesize','2000000',
                '--user-agent','MunchyBytes-LinkCheck/1.0','--output','/dev/null',
                '--write-out','%{http_code} %{redirect_url}','--url',url]
        result = subprocess.run(args,capture_output=True,text=True,timeout=16)
        code,_,target = result.stdout.partition(' ')
        if code.startswith('2'): return 'ok'
        if code.startswith('3'): return 'redirect '+code+' '+target.split('?')[0][:200]
        if code in ('404','410'): return 'missing '+code
        return 'verify '+(code if code!='000' else 'connection')
    except (ValueError,OSError,subprocess.TimeoutExpired):
        return 'verify connection or URL'

def group(urls):
    results = {}
    for url in urls:
        results[url] = probe(url)
        if results[url]=='verify 429': break
        time.sleep(.3)
    return results

if __name__=='__main__':
    sources=json.loads(Path('reports/urls.json').read_text())
    hosts=defaultdict(list)
    for url in sources: hosts[urlsplit(url).hostname].append(url)
    results={}
    with ThreadPoolExecutor(8) as pool:
        for batch in pool.map(group,hosts.values()): results.update(batch)
    report=[]
    for url,labels in sources.items():
        status=results.get(url,'deferred after rate limit')
        if status!='ok':report.append(f"{status} | {url} | {', '.join(labels)}")
    Path('reports/external.txt').write_text('\n'.join(sorted(report))+'\n')
    print(f'{len(sources)} external links, {len(report)} for review including redirects. See external.txt.')
