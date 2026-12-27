---
name: lisa-cosmology-domain-development
description: Develop and qualify LISA-Cosmology interfaces and domain functionality.
---

# Domain development

LISA observation adapters for detector-independent cosmological stochastic gravitational-wave backgrounds.

Read SPECIFICATIONS.md and ARCHITECTURE.md. Identify the interface and fixture affected by the task, implement the smallest complete change, test valid inputs and invalid boundaries, then document numerical or resource evidence when relevant. Run the repository checks in AGENTS.md.

## Domain workflow

Own observable-level projections of cosmological spectra and mixed background simulations. GW-Cosmology owns physical spectra; LISA-TDI owns instrument response.

Use the implementation checkpoint in TODO.md and its acceptance evidence in DEV_PLAN.md. Establish a minimal independent fixture, then implement the selected capability. For computational changes, measure precision, memory and runtime on representative inputs. Keep documentation and test status synchronized.
