# Gungun Arora's portfolio

A static portfolio site. `index.html` is the main page and `testimonials.html` lists testimonials. Images for the internship sections are in `assets/internships/`.

## Preview and checks

From this folder, run `python3 -m http.server 8000` and open `http://localhost:8000/`. Python 3 and Node.js are needed to run the checks: `python3 -m unittest discover -s tests -v`. Publishing is handled by the repository's GitHub Pages settings; changes on a working branch are not automatically published to the main site unless that branch is configured as the source.

## External services

The contact form uses Formspree; testimonials use Google Apps Script deployments configured in the HTML files. The Apps Script source and service settings are not in this repository. The main page and testimonials page currently reference different deployments; confirm which deployment is authoritative before changing them. Testimonial submission uses an opaque `no-cors` response, so the site cannot verify whether the server accepted a request. A proper fix requires a backend that supports CORS and returns an observable success or failure response. Do not put passwords or private keys into this public repository.

Images and videos should only be published with the necessary permissions. Compress new media before adding it, especially videos, and test on mobile connections. External fonts, YouTube embeds and form services require network access.
