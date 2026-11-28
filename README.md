# Public AI Accountability Observatory

This is an ongoing project exploring how Canadian government departments document the risks and safeguards of automated decision systems through published Algorithmic Impact Assessments (AIAs).

The main question behind the project is simple:

**Do higher-impact government AI systems provide stronger documented safeguards such as human oversight, transparency, testing, monitoring, privacy protection, and opportunities for appeal?**

The project is still in progress. So far, I have built and validated the initial MySQL data foundation, created analytical SQL views, added evidence-quality and provenance fields, and started structuring a verified dataset from published Canadian AIA reports.

I am also using **GitHub Spec Kit and Spec-Driven Development** to define requirements, data models, validation rules, implementation tasks, and quality checks before building each feature.

## Current stack

- MySQL
- Python / Pandas
- Power BI
- GitHub Spec Kit
- Git / GitHub

## Current progress

- Database schema and relationships created
- Analytical SQL views implemented
- Integrity, allowed-value, and provenance checks added
- Synthetic fixture data used for testing
- Around 14 published Canadian AIA reports collected
- Verified AIA dataset workflow currently being developed

## Planned next steps

- Complete manual verification and coding of the collected AIA reports
- Import verified records into MySQL
- Compare safeguard evidence across impact levels
- Build the Power BI accountability observatory
- Identify recurring accountability gaps
- Develop practical policy recommendations

## Note

This project evaluates the **strength and completeness of published documentation**. It does not attempt to declare whether a government AI system is ethical, safe, or legally compliant.

The repository is being updated as the project progresses.
