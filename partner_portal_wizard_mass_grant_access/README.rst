.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

================================
Portal Wizard: Mass Grant Access
================================

* Adds a "Grant Access to All" button to the "Grant portal access" wizard.
* Grants portal access and sends the invitation email to every
  listed contact in one click, instead of clicking "Grant Access" on each line.
* Uses the ``queue_job`` module to send the invites 
* Contacts that already have portal or internal access, or whose email address
  is invalid or used by another user, are skipped.
* If two listed contacts have the same email address, nothing is queued and
  an error names the contacts, so the email addresses can be fixed first.
* Email addresses edited in the wizard list are saved to the contacts before
  the jobs are queued.

Configuration
=============
* Ensure the installation has ``queue_job`` in ``server_wide_modules`` of
  odoo.conf.
* Recommended: limit the jobs of this module to one at a time by 
  configuring the ``[queue_job]`` section of odoo.conf, e.g.
  ``channels = root:2,root.portal_grant_access:1``

Usage
=====
* Select the contacts in the list view.
* Action --> Grant portal access.
* Click "Grant Access to All" and confirm to start the jobs
* View job queue to check for any job errors

Known issues / Roadmap
======================
* An invitation email that cannot be delivered (e.g. SMTP error) does not fail
  the job, as in core. It is listed in Settings → Technical → Emails; resend
  it with "Re-Invite" in the wizard.

Credits
=======

Contributors
------------

* Timo Talvitie <timo.talvitie@futural.fi>

Maintainer
----------

.. image:: https://futural.fi/templates/tawastrap/images/logo.png
   :alt: Futural Oy
   :target: https://futural.fi/

This module is maintained by Futural Oy
