"""Bounded, read-only AGMARKNET pilot. Never publish or log credentials."""
import datetime as dt
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RESOURCE = '9ef84268-d588-465a-a308-a864a43d0070'
ENDPOINT = 'https://api.data.gov.in/resource/' + RESOURCE
SOURCE = 'https://data.gov.in/apis/' + RESOURCE
STATE = 'Telangana'
FIELDS = ('state','district','market','commodity','variety','grade','arrival_date',
          'min_price','max_price','modal_price')
PAGE = 100
MAX_ROWS = 2000
MAX_RESPONSE = 2_000_000

class PilotError(Exception):
    """Safe fixed diagnostic, never contains request URL or response content."""

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise PilotError('Unexpected redirect; stopped without forwarding the key.')

def fetch_page(secret, offset):
    query = urllib.parse.urlencode({'api-key':secret,'format':'json','limit':PAGE,
                                   'offset':offset,'filters[state]':STATE})
    request = urllib.request.Request(ENDPOINT+'?'+query,
                                    headers={'Accept':'application/json',
                                             'User-Agent':'OpenHarvest research pilot'})
    opener = urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(request, timeout=30) as response:
            raw = response.read(MAX_RESPONSE+1)
    except urllib.error.HTTPError as exc:
        raise PilotError('Provider HTTP status '+str(exc.code)+'; check access or retry later.') from None
    except (OSError, ValueError):
        raise PilotError('Provider connection failed; no snapshot created.') from None
    if len(raw) > MAX_RESPONSE:
        raise PilotError('Response exceeded the byte limit.')
    if secret.encode('utf-8') in raw:
        raise PilotError('Response appears to echo the credential; discarded.')
    try:
        result = json.loads(raw, parse_int=str, parse_float=str)
    except (UnicodeError, ValueError):
        raise PilotError('Provider did not return valid JSON.') from None
    return result, hashlib.sha256(raw).hexdigest()

def nonnegative(value):
    if isinstance(value,bool) or not isinstance(value,(str,int)) or not re.fullmatch(r'[0-9]{1,10}',str(value)):
        raise PilotError('Missing or invalid pagination metadata.')
    return int(value)

def parse_date(value):
    for fmt in ('%d/%m/%Y','%Y-%m-%d'):
        try:
            date = dt.datetime.strptime(value,fmt).date()
            if date.strftime(fmt) == value:
                return date.isoformat()
        except ValueError:
            pass
    raise PilotError('Invalid reporting date; review source schema.')

def collect(secret, fetch=fetch_page):
    if not secret or len(secret.strip()) < 16 or len(secret) > 512 or any(c.isspace() for c in secret):
        raise PilotError('Set an authorized AGMARKNET_API_KEY in the environment.')
    records, hashes, identities = [], [], set()
    expected = None
    while True:
        payload, digest = fetch(secret,len(records))
        if not isinstance(payload,dict) or not isinstance(payload.get('records'),list):
            raise PilotError('Provider returned no recognized records collection.')
        if payload.get('status') not in (None,'ok','success','OK','Success'):
            raise PilotError('Provider reported a non-success status.')
        total = nonnegative(payload.get('total'))
        batch = payload['records']
        if expected is None:
            expected = total
            if not 0 < total <= MAX_ROWS:
                raise PilotError('No results or pilot row cap exceeded; no partial snapshot published.')
        if total != expected or not batch or len(batch)>PAGE or len(records)+len(batch)>expected:
            raise PilotError('Pagination changed or incomplete; discard and retry.')
        if 'count' in payload and nonnegative(payload['count']) != len(batch):
            raise PilotError('Page count does not reconcile.')
        for obj in batch:
            if not isinstance(obj,dict) or not all(k in obj for k in FIELDS):
                raise PilotError('Unexpected source record schema.')
            row = {}
            for k in FIELDS:
                value = obj[k]
                if value is None:
                    value = ''
                if not isinstance(value,str) or len(value)>256 or any(ord(c)<32 for c in value) or secret in value:
                    raise PilotError('Unexpected source field; no artifact created.')
                row[k] = value
            if row['state'] != STATE:
                raise PilotError('State filter was not honored; no snapshot created.')
            if any(not row[k].strip() for k in FIELDS[:6]):
                raise PilotError('Incomplete market identity; manual review needed.')
            day = parse_date(row['arrival_date'])
            identity = tuple(row[k] for k in FIELDS[:6])+(day,)
            if identity in identities:
                raise PilotError('Duplicate market identity or unstable pagination; review before publication.')
            identities.add(identity)
            records.append(row)
        hashes.append(digest)
        if len(records)==expected:
            break
    dates = [parse_date(row['arrival_date']) for row in records]
    report = {
        'schema':1,'status':'review_required','scope':STATE,
        'source':SOURCE,'provider':'Directorate of Marketing & Inspection, Ministry of Agriculture & Farmers Welfare, India',
        'dataset':'Current Daily Price of Various Commodities from Various Markets (Mandi)',
        'license':'Government Open Data License - India','license_url':'https://data.gov.in/Godl',
        'retrieved_utc':dt.datetime.now(dt.timezone.utc).isoformat(),
        'reported_total':expected,'records_retrieved':len(records),
        'earliest_arrival_date':min(dates),'latest_arrival_date':max(dates),
        'page_sha256':hashes,'units':'Not established by the pilot; verify against official resource metadata before publication.',
        'limitations':'Bounded state-filtered result only. Pagination count checks do not prove all market coverage or an atomic provider snapshot. Price fields are original strings; run local review before any publication. Not live data.',
    }
    # Check the complete allowlisted artifact, not just the input URL.
    if secret in json.dumps([report,records],ensure_ascii=False):
        raise PilotError('Credential detected in output; discarded.')
    return report,records

def main():
    try:
        report,records = collect(os.environ.get('AGMARKNET_API_KEY',''))
        out = Path('pilot-output/agmarknet-review')
        out.mkdir(parents=True,exist_ok=True)
        # Keep source values in JSON to avoid spreadsheet formula evaluation on opening a CSV.
        (out/'review.json').write_text(json.dumps({'metadata':report,'records':records},
                                       ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print('AGMARKNET pilot: '+str(report['records_retrieved'])+' records; review required; no website update.')
        return 0
    except PilotError as exc:
        print('AGMARKNET: '+str(exc),file=sys.stderr)
    except Exception:
        # Exception details can contain a URL, headers, response content, or credentials.
        print('AGMARKNET: unexpected failure; no publication.',file=sys.stderr)
    return 1

if __name__ == '__main__':
    raise SystemExit(main())
