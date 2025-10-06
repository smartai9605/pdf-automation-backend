import pandas as pd
import os
import json

def load_classification_data():
    """Load classification data from cate.xlsx file"""
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        excel_path = os.path.join(current_dir, 'cate.xlsx')
        
        df = pd.read_excel(excel_path)
        
        classification_dict = {}
        categories_by_super = {}
        
        for _, row in df.iterrows():
            cate = row['CATE']
            super_cate = row['SUPER_CATE']
            meta_data = row['META_DATA'] or ' '
            
            if super_cate not in categories_by_super:
                categories_by_super[super_cate] = []
            categories_by_super[super_cate].append(cate)
            
            classification_dict[cate] = {
                'super_category': super_cate,
                'meta_data': meta_data
            }
        
        formatted_data = {
            'classification_mapping': classification_dict,
            'categories_by_super_category': categories_by_super,
            'description': 'Document classification system with categories and their super-categories',
            'total_categories': len(classification_dict),
            'super_categories': list(categories_by_super.keys())
        }
        
        return formatted_data
        
    except Exception as e:
        print(f"Error loading classification data from Excel: {e}")
        fallback_data = {
            'classification_mapping': {
                'Purchase Agreement': {
                    'super_category': 'Properties',
                    'meta_data': 'Agreement Title, Addendum or Amendment presence, Effective Date, Parties involved (Buyer, Seller), Terms modified or referenced, Signature Dates'
                },
                'Purchase Addendum': {
                    'super_category': 'Properties',
                    'meta_data': 'Commitment Date, Insured Party Name, Policy Amount, Property Address, Schedule A and B details'
                },
                'Title Commitment': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'Draft Settlement Statement': {
                    'super_category': 'Properties',
                    'meta_data': 'Settlement Date, Escrow Officer / Preparer Name, Total Amount Due (Buyer/Seller), Itemized charges and credits'
                },
                'Closing Package': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'Property Transfer Affidavit': {
                    'super_category': 'Properties',
                    'meta_data': 'Property Address, Seller Name, Buyer Name, Exemptions Claimed'
                },
                'Filed Property Transfer Affidavit': {
                    'super_category': 'Properties',
                    'meta_data': 'All Property Tranfer Affidavit fields, Filing Date, Assessor Stamp details'
                },
                'Recorded Deed': {
                    'super_category': 'Properties',
                    'meta_data': 'Recording Date, Grantor and Grantee Names, Property Location, Deed Type'
                },
                'Owners Title Policy': {
                    'super_category': 'Properties',
                    'meta_data': 'Policy Number, Issuer Name, Property Address, Policy Effective Date'
                },
                'Bid Sheet': {
                    'super_category': 'Properties',
                    'meta_data': 'Property Address, General Contractor Name, Budget Amounts'
                },
                'Contractor Invoice': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'Construction Agreement': {
                    'super_category': 'Properties',
                    'meta_data': 'Effective Date, Parties involved, Scope of Work, Payment Terms'
                },
                'Wire Instructions': {
                    'super_category': 'Properties',
                    'meta_data': 'Bank Name, Routing Number (ABA), Account Number, Beneficiary Name, Instructions or Warnings'
                },
                'Rental Registration': {
                    'super_category': 'Properties',
                    'meta_data': 'Registration Number, Owner Name, Property Address, Registration Date'
                },
                'Blight Ticket': {
                    'super_category': 'Properties',
                    'meta_data': 'Violation Date, Owner Name, Property Address, Violation Details'
                },
                'Inspection Report': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'Sewer Drain Scope Inspection': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'Change Orders & Invoices': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'Certificate of Compliance': {
                    'super_category': 'Properties',
                    'meta_data': 'Owner Name, Property Address, Issue Date'
                },
                'Property Tax Bill': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'Property Tax Assessment': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'Utility Notices': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'Department of Appeals and Hearings': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'Closing Cost Adjustments (Checks)': {
                    'super_category': 'Properties',
                    'meta_data': ''
                },
                'RFTA Applicant': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Lease Agreement': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'HAP Contract': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'HAP Adjustment': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Inspection Notice': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'HAP Abatement Notice': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'HAP Termination Notice': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Voucher': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Lease Application': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Estimated HAP Amount': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Pass Inspection Letter': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Failed Inspection Letter': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Lease Renewal Agreement': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Management Transition Forms': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Payment Plan': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Rental Assistance Plan': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Court Order': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
                'Writ of Eviction': {
                    'super_category': 'Leases',
                    'meta_data': 'Tenant Name, Landlord Name, Unit Address, Proposed Rent / Initial Rent to Owner, Contract Dates'
                },
           
            },
            'categories_by_super_category': {
                'Properties': [
                    'Purchase Agreement', 'Purchase Addendum', 'Title Commitment',
                    'Draft Settlement Statement', 'Closing Package', 
                    'Property Transfer Affidavit', 'Filed Property Transfer Affidavit',
                    'Recorded Deed', 'Owners Title Policy', 'Bid Sheet',
                    'Contractor Invoice', 'Construction Agreement', 'Wire Instructions',
                    'Rental Registration', 'Blight Ticket', 'Inspection Report',
                    'Sewer Drain Scope Inspection', 'Change Orders & Invoices',
                    'Certificate of Compliance', 'Property Tax Bill',
                    'Property Tax Assessment', 'Utility Notices',
                    'Department of Appeals and Hearings', 'Closing Cost Adjustments (Checks)'
                ],
                'Leases': [
                    'RFTA Applicant', 'Lease Agreement', 'HAP Contract',
                    'HAP Adjustment', 'Inspection Notice', 'HAP Abatement Notice',
                    'HAP Termination Notice', 'Voucher', 'Lease Application',
                    'Estimated HAP Amount', 'Pass Inspection Letter', 'Failed Inspection Letter',
                    'Lease Renewal Agreement', 'Management Transition Forms', 'Payment Plan',
                    'Rental Assistance Plan', 'Court Order', 'Writ of Eviction'
                ]
            },
            'description': 'Document classification system with categories and their super-categories',
            'total_categories': 19,
            'super_categories': ['Properties', 'Leases']
        }
        return fallback_data

_RAW_CLASSIFICATION_DATA = load_classification_data()

def get_classification_markdown_table(data=None):
    """Get classification data as a markdown table - BEST for LLM understanding"""
    if data is None:
        data = _RAW_CLASSIFICATION_DATA
    
    markdown_table = f"""# Document Classification System
{data['description']}

## Classification Table
| Document Category | Super Category | Description | Meta Data |
|------------------|----------------|-------------|-----------|"""
    
    for super_cat in sorted(data['super_categories']):
        categories = data['categories_by_super_category'][super_cat]
        for i, category in enumerate(sorted(categories)):
            if i == 0:
                markdown_table += f"\n| **{category}** | **{super_cat}** | {super_cat.lower()} related document | {data['classification_mapping'][category]['meta_data']} |"
            else:
                markdown_table += f"\n| {category} | {super_cat} | {super_cat.lower()} related document | {data['classification_mapping'][category]['meta_data']} |"
    
    markdown_table += f"""

## Summary
- **Total Categories**: {data['total_categories']}
- **Super Categories**: {', '.join(data['super_categories'])}
- **Properties Documents**: {len(data['categories_by_super_category'].get('Properties', []))}
- **Lease Documents**: {len(data['categories_by_super_category'].get('Leases', []))}
"""
    
    return markdown_table

def get_classification_simple_table(data=None):
    """Get classification data as a simple ASCII table - Good for terminal/console LLMs"""
    if data is None:
        data = _RAW_CLASSIFICATION_DATA
    
    max_category_width = max(len(cat) for cat in data['classification_mapping'].keys())
    max_super_width = max(len(super_cat) for super_cat in data['super_categories'])
    
    category_width = max(max_category_width, len('Document Category')) + 2
    super_width = max(max_super_width, len('Super Category')) + 2
    
    separator = f"+{'-' * category_width}+{'-' * super_width}+"
    header = f"| {'Document Category':<{category_width-1}}| {'Super Category':<{super_width-1}}|"
    
    table = f"""Document Classification Table
{separator}
{header}
{separator}"""
    
    for super_cat in sorted(data['super_categories']):
        categories = data['categories_by_super_category'][super_cat]
        for category in sorted(categories):
            row = f"| {category:<{category_width-1}}| {super_cat:<{super_width-1}}|"
            table += f"\n{row}"
    
    table += f"\n{separator}"
    table += f"\nTotal: {data['total_categories']} categories in {len(data['super_categories'])} super categories"
    
    return table

def get_classification_csv_format(data=None):
    """Get classification data as CSV format - Good for data processing"""
    if data is None:
        data = _RAW_CLASSIFICATION_DATA
    
    csv_content = "Document Category,Super Category,Category Type\n"
    
    for super_cat in sorted(data['super_categories']):
        categories = data['categories_by_super_category'][super_cat]
        for category in sorted(categories):
            csv_content += f'"{category}","{super_cat}","{super_cat.lower()}_document"\n'
    
    return csv_content

def get_classification_text_format(data=None):
    """Get classification data in a human-readable text format for LLM prompts"""
    if data is None:
        data = _RAW_CLASSIFICATION_DATA
    
    text_format = f"""
Document Classification System:
{data['description']}

Total Categories: {data['total_categories']}
Super Categories: {', '.join(data['super_categories'])}

Detailed Classification:

PROPERTIES DOCUMENTS:
"""
    
    for category in data['categories_by_super_category'].get('Properties', []):
        text_format += f"  • {category}\n"
    
    text_format += "\nLEASE DOCUMENTS:\n"
    for category in data['categories_by_super_category'].get('Leases', []):
        text_format += f"  • {category}\n"
    
    return text_format.strip()

def get_classification_json(data=None):
    """Get classification data as JSON string for API calls or LLM prompts"""
    if data is None:
        data = _RAW_CLASSIFICATION_DATA
    return json.dumps(data, indent=2, ensure_ascii=False)

def get_classification_raw_format(data=None):
    """Get classification data in original raw tab-separated format - for backward compatibility"""
    if data is None:
        data = _RAW_CLASSIFICATION_DATA
    
    raw_format = "CATE\tSUPER_CATE\n"
    
    for category, super_category in data['classification_mapping'].items():
        raw_format += f"{category}\t{super_category}\n"
    
    return raw_format.strip()

def get_best_format_for_llm():
    """Get the recommended format for LLM prompts - Markdown Table"""
    return get_classification_markdown_table()

CLASSIFICATION_DATA = get_classification_markdown_table()

if __name__ == "__main__":
    print(get_classification_markdown_table())
