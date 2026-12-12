.. _starting-upgrading:

=========
Upgrading
=========

From v5.x to v6.0
=================

Supported versions
------------------

Waffle 6.0 requires Python 3.11 or later and Django 5.2 or later. Upgrade
Python and Django before upgrading Waffle.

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
