# Firmware review

Findings are ordered by severity.

1. **High — Radar timeout leaves the last target active indefinitely** — `firmware/human_on_display/radar.h:146-166,188-190`; `firmware/human_on_display/behaviour.h:185-190,551-552`. `isTimedOut()` only raises a diagnostic fault; if UART frames stop while a target is present, `frame_.primary_idx` remains valid, so the state machine stays in STARTLE/TENSE and keeps driving the artwork indefinitely. Clear or age out the target frame after a bounded hold, then let the normal lost-target/recovery path run. The Python simulator does not model UART frame loss, so this condition is not represented there.

2. **High — `nan` config input can disable thermal protection** — `firmware/human_on_display/serial_cli.h:190-192,251-255`; `firmware/human_on_display/behaviour.h:150-152,566-578`. `atof("nan")` yields NaN, and `clampf()` passes NaN through because both comparisons are false. Saving `thermal_crit_c` or `thermal_warn_c` as NaN makes the threshold comparisons false, preventing thermal warning/critical handling after reboot as well. Reject non-finite values before applying any CLI config update, and validate loaded config fields before accepting the NVS blob.

3. **Medium — Heart pulse deadline is not safe across `millis()` wrap** — `firmware/human_on_display/hal_esp32.h:168-171,247-250`. Comparing `millis() >= heart_pulse_end_ms_` fails when the 32-bit clock wraps: a beat near wrap can be cut short, and if the wrapped deadline is exactly zero the sentinel prevents clearing the output. Track pulse start plus width and compare unsigned elapsed time, with a separate active flag.

4. **Medium — Takeover escalation stops counting during deep idle** — `firmware/human_on_display/behaviour.h:234-238,297-300`; `firmware/human_on_display/takeover.h:59-70`. The only uptime accumulation is inside `takeover_.step()`, which the DEEP_IDLE early return skips. Once the room is empty for the deep-idle timeout, long empty-room periods do not advance the advertised cumulative uptime, so takeover frequency escalation can remain far behind wall-clock operating time. Account for elapsed uptime independently of the active behavior-state update.

## Checks with no finding

- The serial line buffer is capped and terminated within bounds; tokenization is also capped. I found no CLI buffer overflow. The firmware emits config JSON but has no JSON input parser to assess.
- LD2450 sign-magnitude decoding matches the documented convention (high bit set means positive; [Hi-Link instruction manual](https://make.net.za/wp-content/datasheets/HLK%20LD2450%20Product%20Instruction%20Manual%20v1.0.pdf)); the unsigned elapsed-time checks in the main loop and radar timeout are wrap-safe.
- Servo degree-to-pulse interpolation and the 50 Hz PCA9685 microsecond-to-tick conversion use consistent units and are clamped to their expected ranges.
