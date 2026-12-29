; Build PUBLICATION-QUALITY, REAL-WIRED LDO symbol, schematic, and 5 testbenches in OpAmp_90nm
; Reuses existing OpAmp_90nm/opamp_2stage hierarchically as Error Amplifier!

procedure(ldoWire(cv pts @optional labelName lpt)
  let((w)
    w = car(schCreateWire(cv "draw" "full" pts 0.0625 0.0625 0.0))
    when(w && labelName && lpt
      schCreateWireLabel(cv w lpt labelName "centerCenter" "R0" "stick" 0.05 nil)
    )
    w
  )
)

procedure(ldoSetMosExact(inst fw l fin w ad pd)
  dbReplaceProp(inst "l" "string" l)
  dbReplaceProp(inst "fw" "string" fw)
  dbReplaceProp(inst "fingers" "string" fin)
  dbReplaceProp(inst "w" "string" w)
  dbReplaceProp(inst "m" "string" "1")
  dbReplaceProp(inst "ad" "string" ad)
  dbReplaceProp(inst "as" "string" ad)
  dbReplaceProp(inst "pd" "string" pd)
  dbReplaceProp(inst "ps" "string" pd)
  dbReplaceProp(inst "editAreaPerim" "boolean" t)
)

procedure(ldoSetProp(inst name val)
  let((cdf p)
    dbReplaceProp(inst name "string" val)
    cdf = cdfGetInstCDF(inst)
    when(cdf
      p = cdfFindParamByName(cdf name)
      when(p p~>value = val)
    )
  )
)

procedure(ldoPin(cv lib cell view name dir pt orient)
  let((mCv inst)
    mCv = dbOpenCellViewByType(lib cell view nil "r")
    inst = schCreatePin(cv mCv name dir nil pt orient)
    dbClose(mCv)
    inst
  )
)

procedure(ldoCheckAndSave(cv tag)
  let((errs)
    errs = schCheck(cv)
    printf("SCH_CHECK %s: errs=%L\n" tag errs)
    dbSave(cv)
    dbClose(cv)
  )
)

let((libName symCv mSymPin cv mOp mPmos mResPoly mLdo mVdc mVpl mIdc mIpl mACap mARes mIprb mGnd)
  libName = "OpAmp_90nm"

  ; ======================================================================
  ; 1) CLEAN SYMBOL: OpAmp_90nm/ldo_90nm/symbol
  ; ======================================================================
  symCv = dbOpenCellViewByType(libName "ldo_90nm" "symbol" "schematicSymbol" "w")
  mSymPin = dbOpenCellViewByType("basic" "sympin" "symbol" "schematicSymbol" "r")
  ; Rectangular IC block body
  dbCreateRect(symCv list("device" "drawing") list(-0.5:-0.5 0.5:0.5))
  ; Pin lead lines
  dbCreateLine(symCv list("device" "drawing") list(-0.75:0.25  -0.5:0.25))   ; VIN
  dbCreateLine(symCv list("device" "drawing") list(-0.75:0.0   -0.5:0.0))    ; VREF
  dbCreateLine(symCv list("device" "drawing") list(-0.75:-0.25 -0.5:-0.25))  ; IBIAS
  dbCreateLine(symCv list("device" "drawing") list( 0.5:0.0     0.75:0.0))   ; VOUT
  dbCreateLine(symCv list("device" "drawing") list( 0.0:-0.5    0.0:-0.75))  ; VSS
  ; Selection box
  dbCreateRect(symCv list("instance" "drawing") list(-0.75:-0.75 0.75:0.5))
  ; Labels
  dbCreateLabel(symCv list("device" "label") 0.0:0.625 "ldo_90nm" "centerCenter" "R0" "stick" 0.0625)
  dbCreateLabel(symCv list("device" "label") 0.0:0.05  "LDO 0.9V" "centerCenter" "R0" "stick" 0.05)
  dbCreateLabel(symCv list("device" "label") 0.0:-0.12 "10mA"     "centerCenter" "R0" "stick" 0.045)
  dbCreateLabel(symCv list("pin" "label") -0.45:0.25  "VIN"   "centerLeft"   "R0" "stick" 0.045)
  dbCreateLabel(symCv list("pin" "label") -0.45:0.0   "VREF"  "centerLeft"   "R0" "stick" 0.045)
  dbCreateLabel(symCv list("pin" "label") -0.45:-0.25 "IBIAS" "centerLeft"   "R0" "stick" 0.045)
  dbCreateLabel(symCv list("pin" "label")  0.45:0.0   "VOUT"  "centerRight"  "R0" "stick" 0.045)
  dbCreateLabel(symCv list("pin" "label")  0.0:-0.42  "VSS"   "centerCenter" "R0" "stick" 0.045)
  ; Symbol pins
  schCreateSymbolPin(symCv mSymPin "VIN"   "inputOutput" -0.75:0.25  "R0")
  schCreateSymbolPin(symCv mSymPin "VREF"  "input"       -0.75:0.0   "R0")
  schCreateSymbolPin(symCv mSymPin "IBIAS" "input"       -0.75:-0.25 "R0")
  schCreateSymbolPin(symCv mSymPin "VOUT"  "output"       0.75:0.0   "R0")
  schCreateSymbolPin(symCv mSymPin "VSS"   "inputOutput"  0.0:-0.75  "R0")
  dbSave(symCv)
  dbClose(symCv)
  dbClose(mSymPin)

  mOp      = dbOpenCellViewByType(libName "opamp_2stage" "symbol" "schematicSymbol" "r")
  mPmos    = dbOpenCellViewByType("gpdk090" "pmos1v" "symbol" "schematicSymbol" "r")
  mResPoly = dbOpenCellViewByType("gpdk090" "resnsppoly" "symbol" "schematicSymbol" "r")

  ; ======================================================================
  ; 2) REAL-WIRED SCHEMATIC: OpAmp_90nm/ldo_90nm/schematic
  ; ======================================================================
  let((I_EA MPASS R1 R2a R2b)
    cv = dbOpenCellViewByType(libName "ldo_90nm" "schematic" "schematic" "w")
    ; I_EA at (0, 0): VINP=(-0.5, 0.25), VINN=(-0.5, -0.25), IBIAS=(-0.25, -0.5), VOUT=(0.625, 0.0), VDD=(0, 0.5), VSS=(0, -0.5)
    I_EA  = dbCreateInst(cv mOp "I_EA" 0.0:0.0 "R0")
    ; MPASS at (1.5, 0.75): G=(1.5, 0.75), S=(1.75, 0.9375), B=(1.75, 0.75), D=(1.75, 0.5625)
    MPASS = dbCreateInst(cv mPmos "MPASS" 1.5:0.75 "R0")
    ldoSetMosExact(MPASS "8u" "200n" "40" "320u" "2.24p" "16.56u")

    ; Feedback divider R1 (10k), R2a (10k), R2b (10k) stacked vertically at x=1.75
    ; R1:  PLUS=(1.75, 0.25),  MINUS=(1.75, -0.125), B=(1.875, 0.0625)
    ; R2a: PLUS=(1.75, -0.375), MINUS=(1.75, -0.75), B=(1.875, -0.5625)
    ; R2b: PLUS=(1.75, -0.9375), MINUS=(1.75, -1.3125), B=(1.875, -1.125)
    R1  = dbCreateInst(cv mResPoly "R1"  1.75:0.25    "R0")
    R2a = dbCreateInst(cv mResPoly "R2a" 1.75:-0.375  "R0")
    R2b = dbCreateInst(cv mResPoly "R2b" 1.75:-0.9375 "R0")
    foreach(rr list(R1 R2a R2b)
      ldoSetProp(rr "segW" "1.5u")
      ldoSetProp(rr "segL" "37.5u")
      ldoSetProp(rr "effW" "1.5u")
      ldoSetProp(rr "effL" "37.5u")
      ldoSetProp(rr "r"    "10k")
    )

    ; I/O Pins
    ldoPin(cv "basic" "iopin" "symbol" "VIN"   "inputOutput" -1.25:1.25  "R0")
    ldoPin(cv "basic" "ipin"  "symbol" "VREF"  "input"       -1.25:-0.25 "R0")
    ldoPin(cv "basic" "ipin"  "symbol" "IBIAS" "input"       -1.25:-0.875 "R0")
    ldoPin(cv "basic" "iopin" "symbol" "VSS"   "inputOutput"  0.0:-1.625 "R0")
    ldoPin(cv "basic" "opin"  "symbol" "VOUT"  "output"       2.625:0.4375 "R0")

    ; --- VIN RAIL (y=1.25) ---
    ldoWire(cv list(-1.25:1.25 1.75:1.25) "VIN" 0.75:1.25)
    ldoWire(cv list(0.0:0.5 0.0:1.25))
    ldoWire(cv list(1.75:0.9375 1.75:1.25))
    ; MPASS Body -> Source (VIN)
    ldoWire(cv list(1.75:0.75 2.0:0.75 2.0:0.9375 1.75:0.9375))

    ; --- VG (EA output -> MPASS Gate) ---
    ldoWire(cv list(0.625:0.0 1.0:0.0 1.0:0.75 1.5:0.75) "VG" 1.0:0.375)

    ; --- VOUT (MPASS Drain -> R1.PLUS -> VOUT pin) ---
    ldoWire(cv list(1.75:0.5625 1.75:0.25))
    ldoWire(cv list(1.75:0.4375 2.625:0.4375) "VOUT" 2.25:0.4375)

    ; --- VFB (R1.MINUS -> R2a.PLUS -> I_EA.VINP) ---
    ldoWire(cv list(1.75:-0.125 1.75:-0.375))
    ldoWire(cv list(1.75:-0.25 1.25:-0.25 1.25:-1.375 -0.875:-1.375 -0.875:0.25 -0.5:0.25) "VFB" -0.875:-0.5)

    ; --- VMID (R2a.MINUS -> R2b.PLUS) ---
    ldoWire(cv list(1.75:-0.75 1.75:-0.9375) "VMID" 1.625:-0.84375)

    ; --- VREF -> I_EA.VINN ---
    ldoWire(cv list(-1.25:-0.25 -0.5:-0.25) "VREF" -1.0:-0.25)

    ; --- IBIAS -> I_EA.IBIAS ---
    ldoWire(cv list(-1.25:-0.875 -0.25:-0.875 -0.25:-0.5) "IBIAS" -0.75:-0.875)

    ; --- VSS RAIL (y=-1.625) ---
    ldoWire(cv list(0.0:-1.625 2.1875:-1.625) "VSS" 0.875:-1.625)
    ldoWire(cv list(0.0:-0.5 0.0:-1.625))
    ldoWire(cv list(1.75:-1.3125 1.75:-1.625))
    ; Resistor bodies R1.B, R2a.B, R2b.B -> vertical bus at x=2.1875 -> VSS
    ldoWire(cv list(1.875:0.0625 2.1875:0.0625 2.1875:-1.625))
    ldoWire(cv list(1.875:-0.5625 2.1875:-0.5625))
    ldoWire(cv list(1.875:-1.125  2.1875:-1.125))

    ldoCheckAndSave(cv "ldo_90nm")
  )

  mLdo  = dbOpenCellViewByType(libName "ldo_90nm" "symbol" "schematicSymbol" "r")
  mVdc  = dbOpenCellViewByType("analogLib" "vdc"    "symbol" "schematicSymbol" "r")
  mVpl  = dbOpenCellViewByType("analogLib" "vpulse" "symbol" "schematicSymbol" "r")
  mIdc  = dbOpenCellViewByType("analogLib" "idc"    "symbol" "schematicSymbol" "r")
  mIpl  = dbOpenCellViewByType("analogLib" "ipulse" "symbol" "schematicSymbol" "r")
  mACap = dbOpenCellViewByType("analogLib" "cap"    "symbol" "schematicSymbol" "r")
  mARes = dbOpenCellViewByType("analogLib" "res"    "symbol" "schematicSymbol" "r")
  mIprb = dbOpenCellViewByType("analogLib" "iprobe" "symbol" "schematicSymbol" "r")
  mGnd  = dbOpenCellViewByType("analogLib" "gnd"    "symbol" "schematicSymbol" "r")

  ; Helper for standard LDO testbench outer wiring (VIN, VREF, IBIAS, VSS, VOUT -> R_ESR+C_L || I_LOAD)
  ; ======================================================================
  ; 3) TESTBENCH 1: OpAmp_90nm/ldo_90nm_dc_tb (DC, Dropout, Line/Load Reg)
  ; ======================================================================
  let((tb I0 V_IN V_REF I_B I_L R_ESR C_L G0 G1 G2 G3 G4 G5)
    tb = dbOpenCellViewByType(libName "ldo_90nm_dc_tb" "schematic" "schematic" "w")
    I0    = dbCreateInst(tb mLdo "I0" 0.0:0.0 "R0")
    V_IN  = dbCreateInst(tb mVdc "V_IN"  -2.0:0.875  "R0") ldoSetProp(V_IN  "vdc" "vin_val")
    V_REF = dbCreateInst(tb mVdc "V_REF" -2.0:0.0    "R0") ldoSetProp(V_REF "vdc" "vref_val")
    I_B   = dbCreateInst(tb mIdc "I_BIAS" -1.375:-0.5 "R0") ldoSetProp(I_B  "idc" "20u")
    R_ESR = dbCreateInst(tb mARes "R_ESR" 1.5:0.0    "R0") ldoSetProp(R_ESR "r"   "resr_val")
    C_L   = dbCreateInst(tb mACap "C_L"   1.5:-0.5625 "R0") ldoSetProp(C_L  "c"   "cl_val")
    I_L   = dbCreateInst(tb mIdc "I_LOAD" 2.25:0.0   "R0") ldoSetProp(I_L   "idc" "iload_val")

    G0 = dbCreateInst(tb mGnd "G0" -2.0:0.375   "R0")
    G1 = dbCreateInst(tb mGnd "G1" -2.0:-0.5    "R0")
    G2 = dbCreateInst(tb mGnd "G2" -1.375:-1.0  "R0")
    G3 = dbCreateInst(tb mGnd "G3"  0.0:-1.0    "R0")
    G4 = dbCreateInst(tb mGnd "G4"  1.5:-1.0625 "R0")
    G5 = dbCreateInst(tb mGnd "G5"  2.25:-0.5   "R0")

    ldoWire(tb list(-2.0:0.875 -1.25:0.875 -1.25:0.25 -0.75:0.25) "VIN" -1.625:0.875)
    ldoWire(tb list(-2.0:0.5 -2.0:0.375))
    ldoWire(tb list(-2.0:0.0 -0.75:0.0) "VREF" -1.5:0.0)
    ldoWire(tb list(-2.0:-0.375 -2.0:-0.5))
    ldoWire(tb list(-1.375:-0.5 -1.375:-0.25 -0.75:-0.25) "IBIAS" -1.0625:-0.25)
    ldoWire(tb list(-1.375:-0.875 -1.375:-1.0))
    ldoWire(tb list(0.0:-0.75 0.0:-1.0))
    ldoWire(tb list(0.75:0.0 2.25:0.0) "VOUT" 1.125:0.0)
    ldoWire(tb list(1.5:-0.375 1.5:-0.5625) "VCAP" 1.5:-0.46875)
    ldoWire(tb list(1.5:-0.9375 1.5:-1.0625))
    ldoWire(tb list(2.25:-0.375 2.25:-0.5))

    ldoCheckAndSave(tb "ldo_90nm_dc_tb")
  )

  ; ======================================================================
  ; 4) TESTBENCH 2: OpAmp_90nm/ldo_90nm_stb_tb (Exact Tian STB via iprobe)
  ; ======================================================================
  let((tb I_EA MPASS R1 R2a R2b IPRB0 V_IN V_REF I_B R_ESR C_L I_L G0 G1 G2 G3 G4 G5)
    tb = dbOpenCellViewByType(libName "ldo_90nm_stb_tb" "schematic" "schematic" "w")
    I_EA  = dbCreateInst(tb mOp "I_EA" 0.0:0.0 "R0")
    MPASS = dbCreateInst(tb mPmos "MPASS" 1.5:0.75 "R0")
    ldoSetMosExact(MPASS "8u" "200n" "40" "320u" "2.24p" "16.56u")
    R1  = dbCreateInst(tb mResPoly "R1"  1.75:0.25    "R0")
    R2a = dbCreateInst(tb mResPoly "R2a" 1.75:-0.375  "R0")
    R2b = dbCreateInst(tb mResPoly "R2b" 1.75:-0.9375 "R0")
    foreach(rr list(R1 R2a R2b)
      ldoSetProp(rr "segW" "1.5u")
      ldoSetProp(rr "segL" "37.5u")
      ldoSetProp(rr "effW" "1.5u")
      ldoSetProp(rr "effL" "37.5u")
      ldoSetProp(rr "r"    "10k")
    )
    ; iprobe in feedback path: PLUS=(-0.875, 0.25), MINUS=(-0.75, 0.25) -> inst origin at (-0.8125, 0.5625)
    IPRB0 = dbCreateInst(tb mIprb "IPRB0" -0.8125:0.5625 "R0")

    V_IN  = dbCreateInst(tb mVdc "V_IN"   -2.25:1.25  "R0") ldoSetProp(V_IN  "vdc" "vin_val")
    V_REF = dbCreateInst(tb mVdc "V_REF"  -2.25:-0.25 "R0") ldoSetProp(V_REF "vdc" "vref_val")
    I_B   = dbCreateInst(tb mIdc "I_BIAS" -1.5:-0.875 "R0") ldoSetProp(I_B   "idc" "20u")
    R_ESR = dbCreateInst(tb mARes "R_ESR"  2.75:0.4375 "R0") ldoSetProp(R_ESR "r"  "resr_val")
    C_L   = dbCreateInst(tb mACap "C_L"    2.75:-0.125 "R0") ldoSetProp(C_L   "c"  "cl_val")
    I_L   = dbCreateInst(tb mIdc "I_LOAD"  3.375:0.4375 "R0") ldoSetProp(I_L  "idc" "iload_val")

    G0 = dbCreateInst(tb mGnd "G0" -2.25:0.75   "R0")
    G1 = dbCreateInst(tb mGnd "G1" -2.25:-0.75  "R0")
    G2 = dbCreateInst(tb mGnd "G2" -1.5:-1.375  "R0")
    G3 = dbCreateInst(tb mGnd "G3"  0.0:-1.75   "R0")
    G4 = dbCreateInst(tb mGnd "G4"  2.75:-0.625 "R0")
    G5 = dbCreateInst(tb mGnd "G5"  3.375:-0.0625 "R0")

    ; VIN rail
    ldoWire(tb list(-2.25:1.25 1.75:1.25) "VIN" 0.75:1.25)
    ldoWire(tb list(-2.25:0.875 -2.25:0.75))
    ldoWire(tb list(0.0:0.5 0.0:1.25))
    ldoWire(tb list(1.75:0.9375 1.75:1.25))
    ldoWire(tb list(1.75:0.75 2.0:0.75 2.0:0.9375 1.75:0.9375))
    ; VG
    ldoWire(tb list(0.625:0.0 1.0:0.0 1.0:0.75 1.5:0.75) "VG" 1.0:0.375)
    ; VOUT -> R_ESR + C_L || I_LOAD
    ldoWire(tb list(1.75:0.5625 1.75:0.25))
    ldoWire(tb list(1.75:0.4375 3.375:0.4375) "VOUT" 2.375:0.4375)
    ldoWire(tb list(2.75:0.0625 2.75:-0.125))
    ldoWire(tb list(2.75:-0.5 2.75:-0.625))
    ldoWire(tb list(3.375:0.0625 3.375:-0.0625))
    ; VFB -> IPRB0.PLUS (-0.875, 0.25) -> IPRB0.MINUS (-0.75, 0.25) -> I_EA.VINP (-0.5, 0.25)
    ldoWire(tb list(1.75:-0.125 1.75:-0.375))
    ldoWire(tb list(1.75:-0.25 1.25:-0.25 1.25:-1.375 -1.125:-1.375 -1.125:0.25 -0.875:0.25) "VFB" -1.125:-0.5)
    ldoWire(tb list(-0.75:0.25 -0.5:0.25) "VFB_IN" -0.625:0.25)
    ; VMID
    ldoWire(tb list(1.75:-0.75 1.75:-0.9375))
    ; VREF
    ldoWire(tb list(-2.25:-0.25 -0.5:-0.25) "VREF" -1.625:-0.25)
    ldoWire(tb list(-2.25:-0.625 -2.25:-0.75))
    ; IBIAS
    ldoWire(tb list(-1.5:-0.875 -0.25:-0.875 -0.25:-0.5) "IBIAS" -0.875:-0.875)
    ldoWire(tb list(-1.5:-1.25 -1.5:-1.375))
    ; VSS / gnd! rail
    ldoWire(tb list(0.0:-1.625 2.1875:-1.625))
    ldoWire(tb list(0.0:-0.5 0.0:-1.75))
    ldoWire(tb list(1.75:-1.3125 1.75:-1.625))
    ldoWire(tb list(1.875:0.0625 2.1875:0.0625 2.1875:-1.625))
    ldoWire(tb list(1.875:-0.5625 2.1875:-0.5625))
    ldoWire(tb list(1.875:-1.125  2.1875:-1.125))

    ldoCheckAndSave(tb "ldo_90nm_stb_tb")
  )

  ; ======================================================================
  ; 5) TESTBENCH 3: OpAmp_90nm/ldo_90nm_load_tran_tb (Load Step 0.1 <-> 10 mA)
  ; ======================================================================
  let((tb I0 V_IN V_REF I_B I_L R_ESR C_L G0 G1 G2 G3 G4 G5)
    tb = dbOpenCellViewByType(libName "ldo_90nm_load_tran_tb" "schematic" "schematic" "w")
    I0    = dbCreateInst(tb mLdo "I0" 0.0:0.0 "R0")
    V_IN  = dbCreateInst(tb mVdc "V_IN"  -2.0:0.875  "R0") ldoSetProp(V_IN  "vdc" "vin_val")
    V_REF = dbCreateInst(tb mVdc "V_REF" -2.0:0.0    "R0") ldoSetProp(V_REF "vdc" "0.6")
    I_B   = dbCreateInst(tb mIdc "I_BIAS" -1.375:-0.5 "R0") ldoSetProp(I_B  "idc" "20u")
    R_ESR = dbCreateInst(tb mARes "R_ESR" 1.5:0.0    "R0") ldoSetProp(R_ESR "r"   "resr_val")
    C_L   = dbCreateInst(tb mACap "C_L"   1.5:-0.5625 "R0") ldoSetProp(C_L  "c"   "cl_val")
    I_L   = dbCreateInst(tb mIpl "I_LOAD" 2.25:0.0   "R0")
    ldoSetProp(I_L "i1" "100u")
    ldoSetProp(I_L "i2" "10m")
    ldoSetProp(I_L "td" "5u")
    ldoSetProp(I_L "tr" "100n")
    ldoSetProp(I_L "tf" "100n")
    ldoSetProp(I_L "pw" "25u")
    ldoSetProp(I_L "per" "50u")

    G0 = dbCreateInst(tb mGnd "G0" -2.0:0.375   "R0")
    G1 = dbCreateInst(tb mGnd "G1" -2.0:-0.5    "R0")
    G2 = dbCreateInst(tb mGnd "G2" -1.375:-1.0  "R0")
    G3 = dbCreateInst(tb mGnd "G3"  0.0:-1.0    "R0")
    G4 = dbCreateInst(tb mGnd "G4"  1.5:-1.0625 "R0")
    G5 = dbCreateInst(tb mGnd "G5"  2.25:-0.5   "R0")

    ldoWire(tb list(-2.0:0.875 -1.25:0.875 -1.25:0.25 -0.75:0.25) "VIN" -1.625:0.875)
    ldoWire(tb list(-2.0:0.5 -2.0:0.375))
    ldoWire(tb list(-2.0:0.0 -0.75:0.0) "VREF" -1.5:0.0)
    ldoWire(tb list(-2.0:-0.375 -2.0:-0.5))
    ldoWire(tb list(-1.375:-0.5 -1.375:-0.25 -0.75:-0.25) "IBIAS" -1.0625:-0.25)
    ldoWire(tb list(-1.375:-0.875 -1.375:-1.0))
    ldoWire(tb list(0.0:-0.75 0.0:-1.0))
    ldoWire(tb list(0.75:0.0 2.25:0.0) "VOUT" 1.125:0.0)
    ldoWire(tb list(1.5:-0.375 1.5:-0.5625) "VCAP" 1.5:-0.46875)
    ldoWire(tb list(1.5:-0.9375 1.5:-1.0625))
    ldoWire(tb list(2.25:-0.375 2.25:-0.5))

    ldoCheckAndSave(tb "ldo_90nm_load_tran_tb")
  )

  ; ======================================================================
  ; 6) TESTBENCH 4: OpAmp_90nm/ldo_90nm_line_tran_tb (Line Step 1.10 <-> 1.32 V)
  ; ======================================================================
  let((tb I0 V_IN V_REF I_B I_L R_ESR C_L G0 G1 G2 G3 G4 G5)
    tb = dbOpenCellViewByType(libName "ldo_90nm_line_tran_tb" "schematic" "schematic" "w")
    I0    = dbCreateInst(tb mLdo "I0" 0.0:0.0 "R0")
    V_IN  = dbCreateInst(tb mVpl "V_IN"  -2.0:0.875  "R0")
    ldoSetProp(V_IN "v1" "1.1")
    ldoSetProp(V_IN "v2" "1.32")
    ldoSetProp(V_IN "td" "5u")
    ldoSetProp(V_IN "tr" "1u")
    ldoSetProp(V_IN "tf" "1u")
    ldoSetProp(V_IN "pw" "25u")
    ldoSetProp(V_IN "per" "50u")
    V_REF = dbCreateInst(tb mVdc "V_REF" -2.0:0.0    "R0") ldoSetProp(V_REF "vdc" "0.6")
    I_B   = dbCreateInst(tb mIdc "I_BIAS" -1.375:-0.5 "R0") ldoSetProp(I_B  "idc" "20u")
    R_ESR = dbCreateInst(tb mARes "R_ESR" 1.5:0.0    "R0") ldoSetProp(R_ESR "r"   "resr_val")
    C_L   = dbCreateInst(tb mACap "C_L"   1.5:-0.5625 "R0") ldoSetProp(C_L  "c"   "cl_val")
    I_L   = dbCreateInst(tb mIdc "I_LOAD" 2.25:0.0   "R0") ldoSetProp(I_L   "idc" "iload_val")

    G0 = dbCreateInst(tb mGnd "G0" -2.0:0.375   "R0")
    G1 = dbCreateInst(tb mGnd "G1" -2.0:-0.5    "R0")
    G2 = dbCreateInst(tb mGnd "G2" -1.375:-1.0  "R0")
    G3 = dbCreateInst(tb mGnd "G3"  0.0:-1.0    "R0")
    G4 = dbCreateInst(tb mGnd "G4"  1.5:-1.0625 "R0")
    G5 = dbCreateInst(tb mGnd "G5"  2.25:-0.5   "R0")

    ldoWire(tb list(-2.0:0.875 -1.25:0.875 -1.25:0.25 -0.75:0.25) "VIN" -1.625:0.875)
    ldoWire(tb list(-2.0:0.5 -2.0:0.375))
    ldoWire(tb list(-2.0:0.0 -0.75:0.0) "VREF" -1.5:0.0)
    ldoWire(tb list(-2.0:-0.375 -2.0:-0.5))
    ldoWire(tb list(-1.375:-0.5 -1.375:-0.25 -0.75:-0.25) "IBIAS" -1.0625:-0.25)
    ldoWire(tb list(-1.375:-0.875 -1.375:-1.0))
    ldoWire(tb list(0.0:-0.75 0.0:-1.0))
    ldoWire(tb list(0.75:0.0 2.25:0.0) "VOUT" 1.125:0.0)
    ldoWire(tb list(1.5:-0.375 1.5:-0.5625) "VCAP" 1.5:-0.46875)
    ldoWire(tb list(1.5:-0.9375 1.5:-1.0625))
    ldoWire(tb list(2.25:-0.375 2.25:-0.5))

    ldoCheckAndSave(tb "ldo_90nm_line_tran_tb")
  )

  ; ======================================================================
  ; 7) TESTBENCH 5: OpAmp_90nm/ldo_90nm_psrr_tb (PSRR & Output Noise)
  ; ======================================================================
  let((tb I0 V_IN V_REF I_B I_L R_ESR C_L G0 G1 G2 G3 G4 G5)
    tb = dbOpenCellViewByType(libName "ldo_90nm_psrr_tb" "schematic" "schematic" "w")
    I0    = dbCreateInst(tb mLdo "I0" 0.0:0.0 "R0")
    V_IN  = dbCreateInst(tb mVdc "V_IN"  -2.0:0.875  "R0")
    ldoSetProp(V_IN "vdc" "vin_val")
    ldoSetProp(V_IN "acm" "1")
    V_REF = dbCreateInst(tb mVdc "V_REF" -2.0:0.0    "R0") ldoSetProp(V_REF "vdc" "0.6")
    I_B   = dbCreateInst(tb mIdc "I_BIAS" -1.375:-0.5 "R0") ldoSetProp(I_B  "idc" "20u")
    R_ESR = dbCreateInst(tb mARes "R_ESR" 1.5:0.0    "R0") ldoSetProp(R_ESR "r"   "resr_val")
    C_L   = dbCreateInst(tb mACap "C_L"   1.5:-0.5625 "R0") ldoSetProp(C_L  "c"   "cl_val")
    I_L   = dbCreateInst(tb mIdc "I_LOAD" 2.25:0.0   "R0") ldoSetProp(I_L   "idc" "iload_val")

    G0 = dbCreateInst(tb mGnd "G0" -2.0:0.375   "R0")
    G1 = dbCreateInst(tb mGnd "G1" -2.0:-0.5    "R0")
    G2 = dbCreateInst(tb mGnd "G2" -1.375:-1.0  "R0")
    G3 = dbCreateInst(tb mGnd "G3"  0.0:-1.0    "R0")
    G4 = dbCreateInst(tb mGnd "G4"  1.5:-1.0625 "R0")
    G5 = dbCreateInst(tb mGnd "G5"  2.25:-0.5   "R0")

    ldoWire(tb list(-2.0:0.875 -1.25:0.875 -1.25:0.25 -0.75:0.25) "VIN" -1.625:0.875)
    ldoWire(tb list(-2.0:0.5 -2.0:0.375))
    ldoWire(tb list(-2.0:0.0 -0.75:0.0) "VREF" -1.5:0.0)
    ldoWire(tb list(-2.0:-0.375 -2.0:-0.5))
    ldoWire(tb list(-1.375:-0.5 -1.375:-0.25 -0.75:-0.25) "IBIAS" -1.0625:-0.25)
    ldoWire(tb list(-1.375:-0.875 -1.375:-1.0))
    ldoWire(tb list(0.0:-0.75 0.0:-1.0))
    ldoWire(tb list(0.75:0.0 2.25:0.0) "VOUT" 1.125:0.0)
    ldoWire(tb list(1.5:-0.375 1.5:-0.5625) "VCAP" 1.5:-0.46875)
    ldoWire(tb list(1.5:-0.9375 1.5:-1.0625))
    ldoWire(tb list(2.25:-0.375 2.25:-0.5))

    ldoCheckAndSave(tb "ldo_90nm_psrr_tb")
  )

  dbClose(mOp) dbClose(mPmos) dbClose(mResPoly) dbClose(mLdo)
  dbClose(mVdc) dbClose(mVpl) dbClose(mIdc) dbClose(mIpl)
  dbClose(mACap) dbClose(mARes) dbClose(mIprb) dbClose(mGnd)
  printf("CREATE_LDO_ALL_DONE\n")
)
exit()
