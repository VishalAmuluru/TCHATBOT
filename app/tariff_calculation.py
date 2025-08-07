# app/tariff_calculation.py
"""
Simple landed cost calculator for imports.
Shows duties, costs, and savings opportunities.
"""

import re
import logging

logger = logging.getLogger(__name__)

def calculate_total_landed_cost(product_details, import_quantity=1):
    """
    Calculate what you'll actually pay to import this product.
    """
    try:
        # Get the base cost per unit
        unit_cost = get_cost_from_string(product_details.get('Estimated_Landed_Cost', '0'))
        
        if unit_cost <= 0:
            return show_cost_error(product_details, "No cost data available")
        
        # Calculate total cost
        total_cost = unit_cost * import_quantity
        
        # Get duty information
        general_duty = product_details.get('General_Duty_Rate', 'Unknown')
        fta_duty = product_details.get('Special_Duty_Rate', 'Unknown')
        
        return create_cost_summary(
            product_details, import_quantity, unit_cost, 
            total_cost, general_duty, fta_duty
        )
        
    except Exception as e:
        logger.error(f"Cost calculation failed: {e}")
        return show_cost_error(product_details, "Calculation error")

def get_cost_from_string(cost_text):
    """
    Extract dollar amount from text like '$698.12' or '$2,500/ton'.
    """
    if not cost_text or cost_text == 'N/A':
        return 0.0
    
    # Remove $ and commas, keep numbers and decimal
    clean_text = str(cost_text).replace('$', '').replace(',', '')
    
    # Find first number
    number_match = re.search(r'\d+\.?\d*', clean_text)
    
    if number_match:
        try:
            return float(number_match.group())
        except ValueError:
            return 0.0
    
    return 0.0

def create_cost_summary(product_info, quantity, unit_cost, total_cost, general_rate, fta_rate):
    """
    Create a clean summary of costs and duties.
    """
    product_name = product_info.get('Description', 'Unknown Product')
    hts_code = product_info.get('HTS_Code', 'N/A')
    origin = product_info.get('Country_of_Origin', 'Unknown')
    
    # Calculate potential savings
    savings_tip = get_savings_tip(general_rate, fta_rate, origin)
    
    return f"""
## 💰 Import Cost Analysis

**Product:** {product_name}  
**HTS Code:** `{hts_code}`  
**Origin:** {origin}

### Cost Breakdown

| Item | Amount |
|------|--------|
| **Unit Cost** | ${unit_cost:,.2f} |
| **Quantity** | {quantity:,} |
| **General Duty** | {general_rate} |
| **FTA Rate** | {fta_rate} |

### 📊 **Total Cost: ${total_cost:,.2f}**

{savings_tip}

### 💡 **Ways to Save:**
- Verify your supplier qualifies for FTA rates
- Check if alternative countries offer better duties
- Confirm your HTS classification is optimal

*Costs include current duty rates and shipping estimates*
"""

def get_savings_tip(general_rate, fta_rate, origin):
    """
    Provide specific savings advice based on the product's rates.
    """
    if fta_rate and 'free' in fta_rate.lower():
        return f"**Good news:** {origin} qualifies for duty-free import under FTA!"
    
    if general_rate and fta_rate:
        try:
            # Extract percentages for comparison
            general_num = float(re.findall(r'\d+\.?\d*', general_rate)[0])
            if 'free' not in fta_rate.lower():
                fta_num = float(re.findall(r'\d+\.?\d*', fta_rate)[0])
                if fta_num < general_num:
                    savings = general_num - fta_num
                    return f"**Savings opportunity:** FTA rate is {savings:.1f}% lower than general rate"
        except (IndexError, ValueError):
            pass
    
    return f"**Current rate:** {general_rate} from {origin}"

def show_cost_error(product_info, reason):
    """
    Show helpful error message when calculation fails.
    """
    product_name = product_info.get('Description', 'Selected product')
    
    return f"""
## ❌ Cannot Calculate Costs

**Product:** {product_name}  
**Problem:** {reason}

### What to do:
1. Try another product search
2. Check if product data is complete
3. Contact support for help

**Other tools available:**
- International Tariff Simulation
- Material Optimization
- Country comparison features
"""
