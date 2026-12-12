.. _starting-upgrading:

=========
Upgrading
=========

From v5.x to v6.0
=================

Supported versions
------------------

Waffle 6.0 supports Python 3.11 through 3.15 and Django 5.2, 6.0, and 6.1.
Upgrade Django to 5.2 or later and Python to 3.11 or later before upgrading
Waffle.

Flags with ``everyone`` set to False
------------------------------------

When a flag's ``everyone`` field is False, the flag is now inactive for every
user, even users or groups listed on the flag. To enable a flag for specific
users or groups, set ``everyone`` to unknown (``None``).

HttpOnly cookies
----------------

Flag (``dwf_*``) and testing (``dwft_*``) cookies are now HttpOnly by default,
so JavaScript cannot read them. If your own JavaScript reads or writes Waffle
cookies, set ``WAFFLE_COOKIE_HTTPONLY = False``. WaffleJS is not affected.

Secure testing cookies
----------------------

Testing cookies now honour ``WAFFLE_SECURE``, which defaults to True. Browsers
do not store them over plain HTTP, except on ``localhost``. To use testing mode
over plain HTTP elsewhere, set ``WAFFLE_SECURE = False``.

Swapped models and migrations
-----------------------------

The initial migrations now mark the flag, switch, and sample models as
swappable. If you swap these models, new installs no longer create unused
``waffle_*`` tables. Existing installs keep any such tables, and Waffle does
not drop them.

From v0.10.x to v0.11
=====================

Jinja2 Templates
----------------

Waffle no longer supports `jingo's <http://jingo.readthedocs.org/>`
automatic helper import, but now ships with a `Jinja2
<http://jinja.pocoo.org/>` extension that supports multiple Jinja2
template loaders for Django. See the :ref:`installation docs
<installation-settings-templates>` for details on how to install this
extension.
