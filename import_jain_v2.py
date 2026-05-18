#!/usr/bin/env python3
# Jain Contacts CSV Importer v2
# Handles: salary parsing, experience parsing, email_contact field,
#          do_not_contact flag, deduplication, state normalisation
#
# pip install supabase python-dotenv
# python import_jain_v2.py --file merged_deduped.csv
# python import_jain_v2.py --file merged_deduped.csv --limit 500  (test)
# python import_jain_v2.py --file merged_deduped.csv --batch 200  (full)
#
# After full import run these in Supabase SQL Editor:
#   UPDATE jain_contacts SET salary_lacs = parse_salary_to_lacs(salary_raw);
#   UPDATE jain_contacts SET experience_months = parse_experience_months(work_experience);

import os, csv, re, argparse
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()
SB = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_KEY"])

# State normalisation map
STATE_MAP = {
    "INDIA": None, "India": None,
    "UP": "UTTAR PRADESH", "MP": "MADHYA PRADESH",
    "MH": "MAHARASHTRA", "TN": "TAMIL NADU",
    "KA": "KARNATAKA", "GJ": "GUJARAT",
    "RJ": "RAJASTHAN", "DL": "DELHI",
    "HR": "HARYANA", "PB": "PUNJAB",
    "WB": "WEST BENGAL", "OR": "ODISHA",
    "AP": "ANDHRA PRADESH", "TS": "TELANGANA",
    "KL": "KERALA", "CG": "CHHATTISGARH",
    "CHHATISGARH": "CHHATTISGARH",
    "CHATTISGARH": "CHHATTISGARH",
    "JH": "JHARKHAND", "HP": "HIMACHAL PRADESH",
    "UK": "UTTARAKHAND", "AS": "ASSAM",
    "BR": "BIHAR", "J&K": "JAMMU AND KASHMIR",
}

def clean(val):
    if val is None:
        return None
    s = str(val).strip().lstrip('\ufeff').strip()
    return s if s and s.lower() not in ('nan','none','null','-','n/a','na') else None

def norm_mobile(val):
    if not val:
        return None
    v = re.sub(r'[^\d]', '', str(val))
    if v.startswith('91') and len(v) == 12:
        v = v[2:]
    if v.startswith('0') and len(v) == 11:
        v = v[1:]
    return v if 8 <= len(v) <= 12 else None

def norm_state(val):
    if not val:
        return None
    v = val.strip().upper()
    return STATE_MAP.get(v, v) if v else None

def parse_salary_lacs(raw):
    if not raw:
        return None
    nums = re.findall(r'\d+\.?\d*', raw)
    if nums:
        try:
            return round(float(nums[0]), 2)
        except Exception:
            pass
    return None

def parse_exp_months(raw):
    if not raw:
        return None
    years = months = 0
    m = re.search(r'(\d+)\s*[Yy]ear', raw)
    if m:
        years = int(m.group(1))
    m = re.search(r'(\d+)\s*[Mm]onth', raw)
    if m:
        months = int(m.group(1))
    total = years * 12 + months
    return total if total > 0 else None

def norm_email(val):
    if not val:
        return None
    v = val.strip().lower()
    if '@' not in v:
        return None
    return v if len(v) >= 5 else None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--batch", type=int, default=200)
    args = parser.parse_args()

    print("Reading", args.file)
    rows = []
    with open(args.file, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    if args.limit:
        rows = rows[:args.limit]

    total = len(rows)
    print("Processing", total, "rows...")

    imported = skipped = errors = 0
    batch = []

    for i, row in enumerate(rows):
        name = clean(row.get('name'))
        if not name:
            skipped += 1
            continue

        mobile = norm_mobile(clean(row.get('mobile')))
        email  = norm_email(clean(row.get('email')))
        email2 = norm_email(clean(row.get('email_contact')))

        # build dedupe key
        dedupe = clean(row.get('dedupe_key'))
        if not dedupe:
            parts = [mobile or '', email or email2 or '']
            dedupe = '|'.join(parts)
        if dedupe in ('|', '||', ''):
            skipped += 1
            continue

        salary_raw  = clean(row.get('salary'))
        salary_lacs = parse_salary_lacs(salary_raw)
        work_exp    = clean(row.get('work_experience'))
        exp_months  = parse_exp_months(work_exp)

        record = {
            "name":             name,
            "mobile":           mobile,
            "email":            email,
            "email_contact":    email2,
            "address":          clean(row.get('address')),
            "city":             clean(row.get('city')),
            "pincode":          clean(row.get('pincode')),
            "state":            norm_state(clean(row.get('state'))),
            "company":          clean(row.get('company')),
            "salary_raw":       salary_raw,
            "salary_lacs":      salary_lacs,
            "work_experience":  work_exp,
            "experience_months": exp_months,
            "level":            clean(row.get('level')),
            "source_file":      clean(row.get('source_file')),
            "source_sheet":     clean(row.get('source_sheet')),
            "dedupe_key":       dedupe,
        }
        # strip None values
        record = {k: v for k, v in record.items() if v is not None}
        batch.append(record)

        if len(batch) >= args.batch:
            try:
                SB.table("jain_contacts").upsert(
                    batch, on_conflict="dedupe_key"
                ).execute()
                imported += len(batch)
            except Exception as e:
                errors += len(batch)
                print("  BATCH ERROR at row", i, ":", str(e)[:200])
            batch = []
            pct = round(100 * (i+1) / total)
            print(f"{i+1}/{total} ({pct}%) imported={imported} skipped={skipped} errors={errors}")

    if batch:
        try:
            SB.table("jain_contacts").upsert(
                batch, on_conflict="dedupe_key"
            ).execute()
            imported += len(batch)
        except Exception as e:
            errors += len(batch)
            print("Final batch error:", str(e)[:200])

    print("\n--- Complete ---")
    print(f"Imported : {imported}")
    print(f"Skipped  : {skipped}")
    print(f"Errors   : {errors}")
    print()
    print("Now run these in Supabase SQL Editor:")
    print("  UPDATE jain_contacts SET salary_lacs = parse_salary_to_lacs(salary_raw);")
    print("  UPDATE jain_contacts SET experience_months = parse_experience_months(work_experience);")

if __name__ == "__main__":
    main()
