# Wordlists for ReconFusion

This directory contains wordlists for various reconnaissance tools.

## Recommended Wordlists

### For Directory Brute Forcing (Gobuster)
- Download SecLists: https://github.com/danielmiessler/SecLists
- Place in this directory:
  - `SecLists/Discovery/Web-Content/directory-list-2.3-medium.txt`
  - `SecLists/Discovery/Web-Content/common.txt`

### For Subdomain Enumeration
- `subdomains-top1million-5000.txt` from SecLists

## Quick Setup

```powershell
# Download SecLists
cd wordlists
git clone https://github.com/danielmiessler/SecLists.git
```

## Default Wordlists

The application will use these paths by default:
- Directories: `/wordlists/SecLists/Discovery/Web-Content/directory-list-2.3-medium.txt`
- Subdomains: `/wordlists/SecLists/Discovery/DNS/subdomains-top1million-5000.txt`

If wordlists are not found, modules will use smaller built-in lists as fallback.
