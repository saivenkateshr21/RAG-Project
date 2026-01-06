import re

def test_logic():
    query = "CSE placements in 2019-20"
    query_lower = query.strip().lower()
    
    # Year detection
    years_found = re.findall(r'\b(20\d{2}-\d{2,4}|20\d{2})\b', query_lower)
    print(f"Years found: {years_found}")
    
    # Department detection
    words = re.findall(r'\b\w+\b', query_lower)
    print(f"Words: {words}")
    
    dept_mapping = {'cse': 'cse', 'cs': 'cse'}
    found_depts = [dept_mapping[w] for w in words if w in dept_mapping]
    print(f"Found depts: {found_depts}")
    
    # Line validation
    line = "2019-20,1,CSE,15501A0528,DEVARAPALLI NAVEENA,Allsec Technologies"
    line_lower = line.lower()
    print(f"\nTesting line: {line}")
    
    # Dept match (current logic)
    d = "cse"
    match = re.search(rf'\b{re.escape(d)}\b', line_lower)
    print(f"Dept match ('{d}'): {bool(match)}")
    
    # Year match (current logic)
    yr = "2019-20"
    # Wait! line_parts logic
    line_parts = [p.strip() for p in re.split(r'[,\t]| {2,}', line_lower)]
    print(f"Line parts: {line_parts}")
    yr_in_parts = yr in line_parts
    yr_sub_match = any(yr in p for p in line_parts)
    print(f"Year in parts: {yr_in_parts}, Year sub-match: {yr_sub_match}")

if __name__ == "__main__":
    test_logic()
