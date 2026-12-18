.PHONY: test serve

test:
	python3 -m unittest discover -s tests
	python3 scripts/check_site.py public

# Serves the site as Workers static assets do, with clean URLs and the 404 page.
serve:
	npx wrangler dev
