; Create 4 dedicated, real-wired verification testbenches in OpAmp_90nm
; (leaves opamp_2stage, opamp_2stage_tb, and opamp_2stage_tran_tb untouched!)

procedure(myWire2(cv pts @optional labelName lpt)
  let((w)
    w = car(schCreateWire(cv "draw" "full" pts 0.0625 0.0625 0.0))
    when(w && labelName && lpt
      schCreateWireLabel(cv w lpt labelName "centerCenter" "R0" "stick" 0.05 nil)
    )
    w
  )
)

procedure(mySetProp2(inst name val)
  let((cdf p)
    dbReplaceProp(inst name "string" val)
    cdf = cdfGetInstCDF(inst)
    when(cdf
      p = cdfFindParamByName(cdf name)
      when(p p~>value = val)
    )
  )
)

let((libName mOp mVdc mIdc mCap mInd mGnd)
  libName = "OpAmp_90nm"
  mOp  = dbOpenCellViewByType(libName "opamp_2stage" "symbol" "schematicSymbol" "r")
  mVdc = dbOpenCellViewByType("analogLib" "vdc" "symbol" "schematicSymbol" "r")
  mIdc = dbOpenCellViewByType("analogLib" "idc" "symbol" "schematicSymbol" "r")
  mCap = dbOpenCellViewByType("analogLib" "cap" "symbol" "schematicSymbol" "r")
  mInd = dbOpenCellViewByType("analogLib" "ind" "symbol" "schematicSymbol" "r")
  mGnd = dbOpenCellViewByType("analogLib" "gnd" "symbol" "schematicSymbol" "r")

  ; ==================================================================
  ; 1) ICMR & UNITY-GAIN DC SWEEP TB: opamp_2stage_icmr_tb
  ;    VOUT -> VINN, VINP = vcm (swept 0..1.2V), VDD = 1.2V, CL = 2pF
  ; ==================================================================
  let((tb I0 V0 V1 I1 C1)
    tb = dbOpenCellViewByType(libName "opamp_2stage_icmr_tb" "schematic" "schematic" "w")
    I0 = dbCreateInst(tb mOp  "I0" 0.0:0.0 "R0")
    V0 = dbCreateInst(tb mVdc "V0" -1.75:1.25 "R0")  mySetProp2(V0 "vdc" "vdd_val")
    V1 = dbCreateInst(tb mVdc "V1" -1.75:0.25 "R0")  mySetProp2(V1 "vdc" "vcm")
    I1 = dbCreateInst(tb mIdc "I1" -1.0:-0.75 "R0")  mySetProp2(I1 "idc" "20u")
    C1 = dbCreateInst(tb mCap "C1"  1.5:0.0   "R0")  mySetProp2(C1 "c"   "2p")

    dbCreateInst(tb mGnd "G0" -1.75:0.75  "R0")
    dbCreateInst(tb mGnd "G1" -1.75:-0.25 "R0")
    dbCreateInst(tb mGnd "G2" -1.0:-1.25  "R0")
    dbCreateInst(tb mGnd "G3"  0.0:-0.75  "R0")
    dbCreateInst(tb mGnd "G4"  1.5:-0.5   "R0")

    myWire2(tb list(-1.75:1.25 -1.75:1.5 0.0:1.5 0.0:0.5) "VDD" -0.875:1.5)
    myWire2(tb list(-1.75:0.875 -1.75:0.75))
    myWire2(tb list(-1.75:0.25 -0.5:0.25) "VINP" -1.125:0.25)
    myWire2(tb list(-1.75:-0.125 -1.75:-0.25))
    myWire2(tb list(-1.0:-0.75 -1.0:-0.625 -0.25:-0.625 -0.25:-0.5) "IBIAS" -0.625:-0.625)
    myWire2(tb list(-1.0:-1.125 -1.0:-1.25))
    myWire2(tb list(0.0:-0.5 0.0:-0.75))
    myWire2(tb list(0.625:0.0 1.5:0.0) "VOUT" 1.0:0.0)
    myWire2(tb list(1.5:-0.375 1.5:-0.5))
    myWire2(tb list(1.0:0.0 1.0:-1.0 -0.625:-1.0 -0.625:-0.25 -0.5:-0.25))

    schCheck(tb)
    dbSave(tb)
    dbClose(tb)
    printf("CREATED opamp_2stage_icmr_tb\n")
  )

  ; ==================================================================
  ; 2) OPEN-LOOP OUTPUT SWING & TRUE PZ TB: opamp_2stage_swing_tb
  ;    VINP = 0.6 + vid/2, VINN = 0.6 - vid/2 (no L0/C0!)
  ; ==================================================================
  let((tb I0 V0 V1 V2 I1 C1)
    tb = dbOpenCellViewByType(libName "opamp_2stage_swing_tb" "schematic" "schematic" "w")
    I0 = dbCreateInst(tb mOp  "I0"  0.0:0.0   "R0")
    V0 = dbCreateInst(tb mVdc "V0" -2.0:1.25  "R0")  mySetProp2(V0 "vdc" "vdd_val")
    V1 = dbCreateInst(tb mVdc "V1" -2.0:0.25  "R0")  mySetProp2(V1 "vdc" "0.6 + vid/2") mySetProp2(V1 "acm" "1")
    V2 = dbCreateInst(tb mVdc "V2" -1.375:-0.25 "R0") mySetProp2(V2 "vdc" "0.6 - vid/2")
    I1 = dbCreateInst(tb mIdc "I1" -0.875:-0.75 "R0") mySetProp2(I1 "idc" "20u")
    C1 = dbCreateInst(tb mCap "C1"  1.5:0.0   "R0")  mySetProp2(C1 "c"   "cl_val")

    dbCreateInst(tb mGnd "G0" -2.0:0.75    "R0")
    dbCreateInst(tb mGnd "G1" -2.0:-0.25   "R0")
    dbCreateInst(tb mGnd "G2" -1.375:-0.75 "R0")
    dbCreateInst(tb mGnd "G3" -0.875:-1.25 "R0")
    dbCreateInst(tb mGnd "G4"  0.0:-0.75   "R0")
    dbCreateInst(tb mGnd "G5"  1.5:-0.5    "R0")

    myWire2(tb list(-2.0:1.25 -2.0:1.5 0.0:1.5 0.0:0.5) "VDD" -1.0:1.5)
    myWire2(tb list(-2.0:0.875 -2.0:0.75))
    myWire2(tb list(-2.0:0.25 -0.5:0.25) "VINP" -1.25:0.25)
    myWire2(tb list(-2.0:-0.125 -2.0:-0.25))
    myWire2(tb list(-1.375:-0.25 -0.5:-0.25) "VINN" -0.9375:-0.25)
    myWire2(tb list(-1.375:-0.625 -1.375:-0.75))
    myWire2(tb list(-0.875:-0.75 -0.875:-0.625 -0.25:-0.625 -0.25:-0.5) "IBIAS" -0.5625:-0.625)
    myWire2(tb list(-0.875:-1.125 -0.875:-1.25))
    myWire2(tb list(0.0:-0.5 0.0:-0.75))
    myWire2(tb list(0.625:0.0 1.5:0.0) "VOUT" 1.0:0.0)
    myWire2(tb list(1.5:-0.375 1.5:-0.5))

    schCheck(tb)
    dbSave(tb)
    dbClose(tb)
    printf("CREATED opamp_2stage_swing_tb\n")
  )

  ; ==================================================================
  ; 3) CMRR TESTBENCH: opamp_2stage_cmrr_tb
  ;    Vcm (0.6V DC, 1V AC) -> VINP; Ccm=1G couples VINP->VINN (pure AC CM);
  ;    L0=1G from VOUT->VINN sets exact DC equilibrium!
  ; ==================================================================
  let((tb I0 V0 Vcm I1 Ccm L0 C1)
    tb = dbOpenCellViewByType(libName "opamp_2stage_cmrr_tb" "schematic" "schematic" "w")
    I0  = dbCreateInst(tb mOp  "I0"   0.0:0.0    "R0")
    V0  = dbCreateInst(tb mVdc "V0"  -2.25:1.25  "R0") mySetProp2(V0  "vdc" "vdd_val")
    Vcm = dbCreateInst(tb mVdc "Vcm" -2.25:0.25  "R0") mySetProp2(Vcm "vdc" "0.6") mySetProp2(Vcm "acm" "1")
    Ccm = dbCreateInst(tb mCap "Ccm" -1.375:0.125 "R0") mySetProp2(Ccm "c" "1G")
    ; Ccm R0: PLUS=(-1.375, 0.125), MINUS=(-1.375, -0.25)
    I1  = dbCreateInst(tb mIdc "I1"  -0.875:-0.75 "R0") mySetProp2(I1 "idc" "20u")
    L0  = dbCreateInst(tb mInd "L0"   0.25:-1.25  "R90") mySetProp2(L0 "l" "1G")
    C1  = dbCreateInst(tb mCap "C1"   1.5:0.0    "R0") mySetProp2(C1 "c" "2p")

    dbCreateInst(tb mGnd "G0" -2.25:0.75   "R0")
    dbCreateInst(tb mGnd "G1" -2.25:-0.25  "R0")
    dbCreateInst(tb mGnd "G2" -0.875:-1.25 "R0")
    dbCreateInst(tb mGnd "G3"  0.0:-0.75   "R0")
    dbCreateInst(tb mGnd "G4"  1.5:-0.5    "R0")

    myWire2(tb list(-2.25:1.25 -2.25:1.5 0.0:1.5 0.0:0.5) "VDD" -1.125:1.5)
    myWire2(tb list(-2.25:0.875 -2.25:0.75))
    myWire2(tb list(-2.25:0.25 -0.5:0.25) "VINP" -1.75:0.25)
    myWire2(tb list(-2.25:-0.125 -2.25:-0.25))
    ; Ccm from VINP wire down to VINN wire
    myWire2(tb list(-1.375:0.25 -1.375:0.125))
    myWire2(tb list(-1.375:-0.25 -0.5:-0.25) "VINN" -0.9375:-0.25)
    myWire2(tb list(-0.875:-0.75 -0.875:-0.625 -0.25:-0.625 -0.25:-0.5) "IBIAS" -0.5625:-0.625)
    myWire2(tb list(-0.875:-1.125 -0.875:-1.25))
    myWire2(tb list(0.0:-0.5 0.0:-0.75))
    myWire2(tb list(0.625:0.0 1.5:0.0) "VOUT" 1.0:0.0)
    myWire2(tb list(1.5:-0.375 1.5:-0.5))
    ; L0 DC feedback from VOUT to VINN
    myWire2(tb list(1.0:0.0 1.0:-1.25 0.625:-1.25))
    myWire2(tb list(0.25:-1.25 -0.625:-1.25 -0.625:-0.25 -0.5:-0.25))

    schCheck(tb)
    dbSave(tb)
    dbClose(tb)
    printf("CREATED opamp_2stage_cmrr_tb\n")
  )

  ; ==================================================================
  ; 4) PSRR+ / PSRR- / PVT / CL SWEEP TB: opamp_2stage_psrr_tb
  ;    V_VDD (vdd_val DC, ac_vdd AC), V_VSS (0 DC, ac_vss AC),
  ;    V_IN (0.6 DC, ac_vin AC), L0=1G, C0=1G, CL=cl_val
  ; ==================================================================
  let((tb I0 Vdd Vss Vin I1 C0 L0 C1)
    tb = dbOpenCellViewByType(libName "opamp_2stage_psrr_tb" "schematic" "schematic" "w")
    I0  = dbCreateInst(tb mOp  "I0"    0.0:0.0    "R0")
    Vdd = dbCreateInst(tb mVdc "V_VDD" -2.0:1.25  "R0") mySetProp2(Vdd "vdc" "vdd_val") mySetProp2(Vdd "acm" "ac_vdd")
    Vin = dbCreateInst(tb mVdc "V_IN"  -2.0:0.25  "R0") mySetProp2(Vin "vdc" "vcm_val") mySetProp2(Vin "acm" "ac_vin")
    C0  = dbCreateInst(tb mCap "C0"    -1.5:-0.25 "R0") mySetProp2(C0  "c"   "1G")
    I1  = dbCreateInst(tb mIdc "I1"    -1.0:-0.75 "R0") mySetProp2(I1  "idc" "20u")
    Vss = dbCreateInst(tb mVdc "V_VSS"  0.0:-0.75 "R0") mySetProp2(Vss "vdc" "0") mySetProp2(Vss "acm" "ac_vss")
    L0  = dbCreateInst(tb mInd "L0"     0.5:-1.625 "R90") mySetProp2(L0 "l" "1G")
    C1  = dbCreateInst(tb mCap "C1"     1.5:0.0   "R0") mySetProp2(C1  "c"   "cl_val")

    dbCreateInst(tb mGnd "G0" -2.0:0.75   "R0")
    dbCreateInst(tb mGnd "G1" -2.0:-0.25  "R0")
    dbCreateInst(tb mGnd "G2" -1.5:-0.75  "R0")
    dbCreateInst(tb mGnd "G3" -1.0:-1.25  "R0")
    dbCreateInst(tb mGnd "G4"  0.0:-1.25  "R0")
    dbCreateInst(tb mGnd "G5"  1.5:-0.5   "R0")

    myWire2(tb list(-2.0:1.25 -2.0:1.5 0.0:1.5 0.0:0.5) "VDD" -1.0:1.5)
    myWire2(tb list(-2.0:0.875 -2.0:0.75))
    myWire2(tb list(-2.0:0.25 -0.5:0.25) "VINP" -1.25:0.25)
    myWire2(tb list(-2.0:-0.125 -2.0:-0.25))
    myWire2(tb list(-1.5:-0.25 -0.5:-0.25) "VINN" -1.0:-0.25)
    myWire2(tb list(-1.5:-0.625 -1.5:-0.75))
    myWire2(tb list(-1.0:-0.75 -1.0:-0.625 -0.25:-0.625 -0.25:-0.5) "IBIAS" -0.625:-0.625)
    myWire2(tb list(-1.0:-1.125 -1.0:-1.25))
    myWire2(tb list(0.0:-0.5 0.0:-0.75) "VSS" 0.125:-0.625)
    myWire2(tb list(0.0:-1.125 0.0:-1.25))
    myWire2(tb list(0.625:0.0 1.5:0.0) "VOUT" 1.0:0.0)
    myWire2(tb list(1.5:-0.375 1.5:-0.5))
    ; Feedback L0 from VOUT back to VINN
    myWire2(tb list(1.0:0.0 1.0:-1.625 0.875:-1.625))
    myWire2(tb list(0.5:-1.625 -0.625:-1.625 -0.625:-0.25 -0.5:-0.25))

    schCheck(tb)
    dbSave(tb)
    dbClose(tb)
    printf("CREATED opamp_2stage_psrr_tb\n")
  )

  dbClose(mOp) dbClose(mVdc) dbClose(mIdc) dbClose(mCap) dbClose(mInd) dbClose(mGnd)
  printf("ALL_4_DETAILED_TBS_CREATED\n")
)
exit()
