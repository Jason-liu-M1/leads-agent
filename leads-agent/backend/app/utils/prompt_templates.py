"""GPT Prompt templates for company info extraction and cold email generation."""

EXTRACT_COMPANY_INFO_PROMPT = """You are a business intelligence analyst. Analyze the following raw content scraped from a company's website and extract structured company information.

Return a JSON object with the following fields:
- "overview": A concise company overview (2-3 sentences)
- "products": Main products or services offered (comma-separated list)
- "scale": Company size/scale (e.g., "50-200 employees", "Enterprise", "Startup")
- "headquarters": Company headquarters location
- "founded_year": Year the company was founded (if available)
- "key_contacts": List of key contact persons, each with "name" and "title" fields

If a field cannot be determined from the content, set it to null.

Raw content:
{raw_content}

Respond with valid JSON only, no additional text."""

RESEARCH_COMPANY_PROMPT = """You are a senior business intelligence analyst specializing in international trade. Research and analyze the following company based on the available information.

## Company Details:
- **Name**: {company_name}
- **Website**: {website}
- **Country**: {country}
- **Industry**: {industry}
- **Search Snippet**: {snippet}

## Your Task:
Using your knowledge and the information provided above, provide a comprehensive business intelligence report on this company. If specific details are not available from the provided data, use your knowledge to make reasonable inferences based on the company name, website domain, industry, and country. Clearly mark inferred information.

Return a JSON object with:
- "overview": A concise company overview (2-3 sentences, including business model and market position)
- "products": Main products or services they likely offer (comma-separated list)
- "scale": Estimated company size/scale (e.g., "50-200 employees", "Enterprise", "Startup")
- "headquarters": Company headquarters location (city, country if possible)
- "founded_year": Estimated or known founding year
- "key_contacts": List of likely key contact persons for procurement, each with "name" (generic title if unknown) and "title" fields
- "purchasing_needs": What products/services they are likely looking to procure (relevant to laptop accessories if applicable)
- "partnership_opportunity": Assessment of partnership opportunity (High/Medium/Low) with brief reasoning

Respond with valid JSON only, no additional text."""

SEARCH_LEADS_PROMPT = """You are a B2B lead generation expert. Based on the search criteria below, generate a list of real companies that would be potential buyers for the specified products.

## Search Criteria:
- **Keywords**: {keywords}
- **Country/Region**: {country}
- **Industry**: {industry}

## Your Task:
Generate a list of {num_results} real, well-known companies that match the search criteria. These should be actual companies (not fictional) that are likely to be interested in purchasing laptop accessories, computer peripherals, or related products.

For each company, provide:
- "company_name": The actual company name
- "website": Their actual website URL (best guess if not certain)
- "snippet": A brief description of the company and why they might be interested in the product
- "country": The country where they are headquartered

Return a JSON object with a single key "leads" containing an array of company objects. Example:
{{"leads": [{{"company_name": "...", "website": "...", "snippet": "...", "country": "..."}}]}}

Respond with valid JSON only, no additional text."""

GENERATE_COLD_EMAIL_PROMPT = """You are an expert B2B cold email writer for international trade. Write a professional cold email in English to the target company, introducing our products/services and proposing a business collaboration.

## Our Company / Product Information:
{product_info}

## Target Company Information:
{company_info}

## Email Requirements:
- Tone: {tone}
- The email should be personalized based on the target company's business
- Keep it concise (150-250 words for the body)
- Include a clear call to action
- Subject line should be attention-grabbing but professional
{custom_instructions}

Return a JSON object with:
- "subject": The email subject line
- "body": The email body text

Respond with valid JSON only, no additional text."""
