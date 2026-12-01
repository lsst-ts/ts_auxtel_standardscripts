.. py:currentmodule:: lsst.ts.auxtel.standardscripts

.. _lsst.ts.auxtel.standardscripts.version_history:

===============
Version History
===============

.. towncrier release notes start

v0.4.2 (2026-12-01)
===================

New Features
------------

- In prepare_for/onsky,py, added short tracking sequence at the end of the script to ensure the ATPtg currentTargetStatus is updated for the start of the night. (`SSW-3282 <https://rubinobs.atlassian.net//browse/SSW-3282>`_)


v0.4.1 (2026-06-30)
===================

New Features
------------

- In prepare_for/onsky.py made vent gate features configurable with skip_vent_gates property. (`OSW-1626 <https://rubinobs.atlassian.net/browse/OSW-1626>`_)
- In prepare_for/vent.py:
  - Updated vent gate index and included PARTIALLY_OPEN as acceptable vent gate status
  - Made vent gate features configurable with skip_vent_gates property.
  - Reduce window for wind speed average to 300s. (`OSW-1626 <https://rubinobs.atlassian.net/browse/OSW-1626>`_)


v0.4.0 (2026-06-22)
===================

New Features
------------

- Added vent gate and extraction fan control to ``PrepareForVent``, and added a vent gate close check to ``PrepareForOnSky``. (`OSW-1626 <https://rubinobs.atlassian.net/browse/OSW-1626>`_)


Bug Fixes
---------

- In focus_sweep_latiss.py, updated LATISS usages. (`OSW-2389 <https://rubinobs.atlassian.net/browse/OSW-2389>`_)


Other Changes and Additions
---------------------------

- In focus_sweep_latiss.py, fixed black formatting. (`OSW-1626 <https://rubinobs.atlassian.net/browse/OSW-1626>`_)


v0.3.2 (2026-06-04)
===================

Bug Fixes
---------

- Add base schema required field inheritance to derived scripts (`DM-53280 <https://rubinobs.atlassian.net/browse/DM-53280>`_)
- Update documentation build configuration for documenteer 1.0+. (`DM-53280.2 <https://rubinobs.atlassian.net/browse/DM-53280.2>`_)
- Update point_azel unit test to include slew_sequentially=False configuration. (`OSW-1805 <https://rubinobs.atlassian.net/browse/OSW-1805>`_)


Other Changes and Additions
---------------------------

- In daytime_checkout scripts, ensure tracking is stopped at end of script. (`OSW-1805 <https://rubinobs.atlassian.net/browse/OSW-1805>`_)
- In ``daytime_checkout/telescope_and_dome_checkout.py``, force home the dome. (`OSW-2207 <https://rubinobs.atlassian.net/browse/OSW-2207>`_)


0.3.1 (2026-01-12)
==================

Other Changes and Additions
---------------------------

- In daytime_checkout/slew_and_take_image_checkout.py, add check that the ATMCS is publishing its target position and the ATPtg receives it. (`OBS-1372 <https://rubinobs.atlassian.net/browse/OBS-1372>`_)


v0.3.0 (2025-10-20)
===================

New Features
------------

- Add ``get_available_imgtypes`` implementation to ``TakeImageLatiss``. (`DM-51409 <https://rubinobs.atlassian.net/browse/DM-51409>`_)


v0.2.0 (2025-08-25)
===================

New Features
------------

- Define ``tcs`` property in ``TakeImageLatiss`` (`DM-49502 <https://rubinobs.atlassian.net/browse/DM-49502>`_)
- In ``track_target_and_take_image.py`` script, pass ``note`` option through to ``take_object`` call and update unit tests. (`DM-49700 <https://rubinobs.atlassian.net/browse/DM-49700>`_)
- Allow ``point_azel.py`` script to receive only one axis. (`DM-51170 <https://rubinobs.atlassian.net/browse/DM-51170>`_)


Bug Fixes
---------

- In latiss_take_sequence.py, add await to start_task when creating LATISS and ATCS. (`DM-49683 <https://rubinobs.atlassian.net/browse/DM-49683>`_)


API Removal or Deprecation
--------------------------

- Remove dependencies on ``lsst.ts.idl`` from all scripts and tests, and use ``lsst.ts.xml`` instead. (`DM-50775 <https://rubinobs.atlassian.net/browse/DM-50775>`_)


Other Changes and Additions
---------------------------

- In prepare_for/onsky.py, add sequense of 3 biases to clear LATISS CCD charge. (`DM-51639 <https://rubinobs.atlassian.net/browse/DM-51639>`_)


v0.1.0 (2025-03-11)
===================

Initial Release
---------------

- New script to turn the Tunable Laser off, i.e. stop propagating (`DM-45743 <https://rubinobs.atlassian.net/browse/DM-45743>`_)
- Split `ts_auxtel_standardscripts` repo from `ts_standardscripts`
  to focus exclusively on auxiliary telescope logic. (`DM-47293 <https://rubinobs.atlassian.net/browse/DM-47293>`_, `DM-48003 <https://rubinobs.atlassian.net/browse/DM-48003>`_)
- Update the implementation of the ignore feature in all scripts to use the ``RemoteGroup.disable_checks_for_components`` method.

  Updated scripts:
  - ``enable_group.py``
  - ``offline_group.py``
  - ``auxtel/disable_ataos_corrections.py``
  - ``auxtel/prepare_for/onsky.py``
  - ``auxtel/prepare_for/co2_cleanup.py``
  - ``auxtel/enable_ataos_corrections.py``
  - ``standby_group.py``
  - ``base_point_azel.py``
  - ``base_track_target.py``
  - ``base_focus_sweep.py``
  - ``maintel/apply_dof.py``
  - ``maintel/offset_camera_hexapod.py``
  - ``maintel/offset_m2_hexapod.py``
  - ``maintel/close_mirror_covers.py``
  - ``maintel/mtmount/unpark_mount.py``
  - ``maintel/mtmount/park_mount.py``
  - ``maintel/base_close_loop.py``
  - ``maintel/open_mirror_covers.py``
  - ``maintel/move_p2p.py``
  - ``maintel/mtdome/slew_dome.py``
  - ``maintel/mtdome/home_dome.py``
  - ``maintel/take_image_anycam.py``
  - ``maintel/take_aos_sequence_comcam.py`` (`DM-47619 <https://rubinobs.atlassian.net/browse/DM-47619>`_)
- In `maintel/m1m3/enable_m1m3_slew_controller_flags.py`, update `run_block`` method to use new `m1m3_in_engineering_mode`` context manager to enter/exit engineering mode when setting slew controller settings. (`DM-47890 <https://rubinobs.atlassian.net/browse/DM-47890>`_)
- Added new property `disable_m1m3_force_balance` with default `false`.
  Maintains the ability to disable the M1M3 balance system, in case
  the coupling effect between the elevation axis and m1m3
  support system, repeats again, driving the system to a huge
  oscillation (`DM-48022 <https://rubinobs.atlassian.net/browse/DM-48022>`_)


Bug Fixes
---------

- In `auxtel/daytime_checkout/slew_and_take_image_checkout.py`, fix how TCS readiness is configured. (`DM-47890 <https://rubinobs.atlassian.net/browse/DM-47890>`_)
- Fixes missing await to start_task on atdome scripts. (`DM-49122 <https://rubinobs.atlassian.net/browse/DM-49122>`_)


Performance Enhancement
-----------------------

- General improvements to kafka compatibility.

  When trying to create the remotes on the init method we usually have some issues with the test cluster.
  By moving these to the configure state, as we have been doing recently with all scripts, it makes the script quicker to start and also reduces load on the testing kafka cluster. (`DM-49122 <https://rubinobs.atlassian.net/browse/DM-49122>`_)


API Removal or Deprecation
--------------------------

- Deprecate `ignore_m1m3` property. (`DM-48022 <https://rubinobs.atlassian.net/browse/DM-48022>`_)


Other Changes and Additions
---------------------------

- Fix unit tests for TakeImageLatiss and ATGetStdFlatDataset to work with new take_image command procedure. (`DM-47667 <https://rubinobs.atlassian.net/browse/DM-47667>`_)
