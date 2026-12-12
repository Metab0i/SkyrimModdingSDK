# SSECKTestRoom: enclosed test cell; floor sits below the z=0 spawn so coc lands on it
file | SSECKTestRoom.esp
master | Skyrim.esm
new | CELL | SSECKTestRoom
set | SSECKTestRoom | DATA | 1
set | SSECKTestRoom | FULL | SSECK Test Room
set | SSECKTestRoom | LTMP | @WhiteRunIntLightingTemplate
set | SSECKTestRoom | XCLL\Ambient Color\Red | 55
set | SSECKTestRoom | XCLL\Ambient Color\Green | 55
set | SSECKTestRoom | XCLL\Ambient Color\Blue | 55
set | SSECKTestRoom | XCLL\Directional Color\Red | 95
set | SSECKTestRoom | XCLL\Directional Color\Green | 88
set | SSECKTestRoom | XCLL\Directional Color\Blue | 75
set | SSECKTestRoom | XCLL\Fog Near | 0
set | SSECKTestRoom | XCLL\Fog Far | 4000
ref | SSECKTestRoomShell | SSECKTestRoom | @NorRmSmMid01 | 0 0 -32 | 0 0 0 | -
ref | SSECKTestChair | SSECKTestRoom | @CommonChair01 | 0 96 -24 | 0 0 0 | -
ref | SSECKTestLightW | SSECKTestRoom | @SolitudeInnLight02XLg | -160 0 136 | 0 0 0 | -
ref | SSECKTestLightE | SSECKTestRoom | @SolitudeInnLight02XLg | 160 0 136 | 0 0 0 | -
ref | SSECKTestWallN | SSECKTestRoom | @WRIntWallStr01 | 0 110 -24 | 0 0 0 | -
ref | SSECKTestWallS | SSECKTestRoom | @WRIntWallStr01 | 0 -110 -24 | 0 0 180 | -
ref | SSECKTestWallE | SSECKTestRoom | @WRIntWallStr01 | 110 0 -24 | 0 0 90 | -
ref | SSECKTestWallW | SSECKTestRoom | @WRIntWallStr01 | -110 0 -24 | 0 0 270 | -
script | SSECKTestChair | SmokeScript
