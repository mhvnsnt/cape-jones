# Leopard King round3 fixed GLB (chunked)

Round3 fixed Leopard King show GLB. Single blob/contents route failed at 47MB; landed as base64 chunks under GitHub limits per standing chunk precedent. Repo glb/leopard_king.glb is still the pre-round3 file until reassembled/committed via git push route.

Reassemble: `python3 reassemble.py` verifies every chunk hash and the full-file sha256 `f76fdbbce88555b6589493c122707aceadc84710defd55b00c0acd57d0097c59` (49260072 bytes), writing `../leopard_king.glb`.
