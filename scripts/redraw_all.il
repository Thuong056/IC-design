; Rebuild PUBLICATION-QUALITY, REAL-WIRED symbol, schematic, and testbenches for OpAmp_90nm

; Helper: create a wire path (list of x:y points)
procedure(myWire(cv pts @optional labelName lpt)
  let((w)
    w = car(schCreateWire(cv "draw" "full" pts 0.0625 0.0625 0.0))
    when(w && labelName && lpt
      schCreateWireLabel(cv w lpt labelName "centerCenter" "R0" "stick" 0.05 nil)
    )
    w
  )
)

; Helper: set MOSFET properties accurately without triggering PasCdfCommitValue reset
procedure(mySetMosExact(inst fw l fin w ad pd)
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

procedure(mySetInstProp(inst name val)
  let((cdf p)
    dbReplaceProp(inst name "string" val)
    cdf = cdfGetInstCDF(inst)
    when(cdf
      p = cdfFindParamByName(cdf name)
      when(p p~>value = val)
    )
  )
)

procedure(myPin(cv lib cell view name dir pt orient)
  let((mCv inst)
    mCv = dbOpenCellViewByType(lib cell view nil "r")
    inst = schCreatePin(cv mCv name dir nil pt orient)
    dbClose(mCv)
    inst
  )
)

let((libName symCv mSymPin cv mPmos mNmos mCap mRes
     M8 M5 M1 M2 M3 M4 M7 M6 Cc Rz
     mOp mVdc mVpl mIdc mACap mInd mGnd)

  libName = "OpAmp_90nm"

  ; ==========================================================
  ; 1) CLEAN SYMBOL: OpAmp_90nm/opamp_2stage/symbol
  ; ==========================================================
  symCv = dbOpenCellViewByType(libName "opamp_2stage" "symbol" "schematicSymbol" "w")
  mSymPin = dbOpenCellViewByType("basic" "sympin" "symbol" "schematicSymbol" "r")
  ; Classic op-amp triangle body
  dbCreatePolygon(symCv list("device" "drawing") list(-0.375:-0.5 -0.375:0.5 0.5:0.0))
  ; Crisp lead lines connecting body to every pin
  dbCreateLine(symCv list("device" "drawing") list(-0.5:0.25 -0.375:0.25))
  dbCreateLine(symCv list("device" "drawing") list(-0.5:-0.25 -0.375:-0.25))
  dbCreateLine(symCv list("device" "drawing") list(0.5:0.0 0.625:0.0))
  dbCreateLine(symCv list("device" "drawing") list(0.0:0.2857 0.0:0.5))
  dbCreateLine(symCv list("device" "drawing") list(0.0:-0.2857 0.0:-0.5))
  dbCreateLine(symCv list("device" "drawing") list(-0.25:-0.4286 -0.25:-0.5))
  ; Selection box
  dbCreateRect(symCv list("instance" "drawing") list(-0.5:-0.5 0.625:0.5))
  ; Labels
  dbCreateLabel(symCv list("device" "label") 0.0:0.65 "opamp_2stage" "centerCenter" "R0" "stick" 0.0625)
  dbCreateLabel(symCv list("pin" "label") -0.3125:0.25 "+" "centerLeft" "R0" "stick" 0.0625)
  dbCreateLabel(symCv list("pin" "label") -0.3125:-0.25 "-" "centerLeft" "R0" "stick" 0.0625)
  dbCreateLabel(symCv list("pin" "label") 0.0:0.375 "VDD" "centerLeft" "R0" "stick" 0.04)
  dbCreateLabel(symCv list("pin" "label") 0.0:-0.375 "VSS" "centerLeft" "R0" "stick" 0.04)
  dbCreateLabel(symCv list("pin" "label") -0.25:-0.625 "IBIAS" "centerCenter" "R0" "stick" 0.04)
  ; Symbol pins
  schCreateSymbolPin(symCv mSymPin "VINP"  "input"       -0.5:0.25  "R0")
  schCreateSymbolPin(symCv mSymPin "VINN"  "input"       -0.5:-0.25 "R0")
  schCreateSymbolPin(symCv mSymPin "IBIAS" "input"       -0.25:-0.5 "R0")
  schCreateSymbolPin(symCv mSymPin "VOUT"  "output"       0.625:0.0 "R0")
  schCreateSymbolPin(symCv mSymPin "VDD"   "inputOutput"  0.0:0.5   "R0")
  schCreateSymbolPin(symCv mSymPin "VSS"   "inputOutput"  0.0:-0.5  "R0")
  dbSave(symCv)
  dbClose(symCv)
  dbClose(mSymPin)

  ; ==========================================================
  ; 2) REAL-WIRED SCHEMATIC: OpAmp_90nm/opamp_2stage/schematic
  ; ==========================================================
  cv = dbOpenCellViewByType(libName "opamp_2stage" "schematic" "schematic" "w")
  mPmos = dbOpenCellViewByType("gpdk090" "pmos1v" "symbol" "schematicSymbol" "r")
  mNmos = dbOpenCellViewByType("gpdk090" "nmos1v" "symbol" "schematicSymbol" "r")
  mCap  = dbOpenCellViewByType("gpdk090" "mimcap" "symbol" "schematicSymbol" "r")
  mRes  = dbOpenCellViewByType("gpdk090" "resnsnpoly" "symbol" "schematicSymbol" "r")

  ; Instances
  M8 = dbCreateInst(cv mPmos "M8" -2.25:1.5  "R0")  mySetMosExact(M8 "2u" "400n" "2"  "4u"  "560f" "4.56u")
  M5 = dbCreateInst(cv mPmos "M5" -0.25:1.5  "R0")  mySetMosExact(M5 "2u" "400n" "4"  "8u"  "560f" "4.56u")
  M7 = dbCreateInst(cv mPmos "M7"  2.75:1.5  "R0")  mySetMosExact(M7 "2u" "400n" "10" "20u" "560f" "4.56u")
  M1 = dbCreateInst(cv mPmos "M1" -1.00:0.5  "R0")  mySetMosExact(M1 "2u" "400n" "6"  "12u" "560f" "4.56u")
  M2 = dbCreateInst(cv mPmos "M2"  1.00:0.5  "MY")  mySetMosExact(M2 "2u" "400n" "6"  "12u" "560f" "4.56u")
  M3 = dbCreateInst(cv mNmos "M3" -0.50:-0.75 "MY") mySetMosExact(M3 "1u" "400n" "2"  "2u"  "280f" "2.56u")
  M4 = dbCreateInst(cv mNmos "M4"  0.50:-0.75 "R0") mySetMosExact(M4 "1u" "400n" "2"  "2u"  "280f" "2.56u")
  M6 = dbCreateInst(cv mNmos "M6"  2.75:-0.75 "R0") mySetMosExact(M6 "1u" "400n" "10" "10u" "280f" "2.56u")

  Cc = dbCreateInst(cv mCap "Cc" 1.625:0.25 "R90")
  mySetInstProp(Cc "w" "31.6u")
  mySetInstProp(Cc "l" "31.6u")
  mySetInstProp(Cc "c" "1p")

  ; Rz rotated R270 so B pin points DOWN to VSS rail!
  ; PLUS=(2.625, 0.25) -> VOUT, MINUS=(2.25, 0.25) -> NZ, B=(2.4375, 0.125) -> VSS
  Rz = dbCreateInst(cv mRes "Rz" 2.625:0.25 "R270")
  mySetInstProp(Rz "segW" "1.5u")
  mySetInstProp(Rz "segL" "18u")
  mySetInstProp(Rz "effW" "1.5u")
  mySetInstProp(Rz "effL" "18u")
  mySetInstProp(Rz "r"    "1.2k")

  ; I/O Pins
  myPin(cv "basic" "iopin" "symbol" "VDD"   "inputOutput"  0.0:2.5    "R0")
  myPin(cv "basic" "iopin" "symbol" "VSS"   "inputOutput"  0.0:-1.5   "R0")
  myPin(cv "basic" "ipin"  "symbol" "IBIAS" "input"       -3.0:1.5    "R0")
  myPin(cv "basic" "ipin"  "symbol" "VINN"  "input"       -1.75:0.5   "R0")
  myPin(cv "basic" "ipin"  "symbol" "VINP"  "input"        1.5:0.5    "MY")
  myPin(cv "basic" "opin"  "symbol" "VOUT"  "output"       3.625:0.25 "R0")

  ; --- VDD RAIL (top, y=2.5) ---
  myWire(cv list(-2.0:2.5 3.0:2.5) "VDD" -1.0:2.5)
  myWire(cv list(-2.0:1.6875 -2.0:2.5))
  myWire(cv list( 0.0:1.6875  0.0:2.5))
  myWire(cv list( 3.0:1.6875  3.0:2.5))
  ; Body ties to VDD for PMOS (M8, M5, M7 -> short to S; M1, M2 -> up to VDD rail)
  myWire(cv list(-2.0:1.5 -1.8125:1.5 -1.8125:1.6875 -2.0:1.6875))
  myWire(cv list( 0.0:1.5  0.1875:1.5  0.1875:1.6875  0.0:1.6875))
  myWire(cv list( 3.0:1.5  3.1875:1.5  3.1875:1.6875  3.0:1.6875))
  myWire(cv list(-0.75:0.5 -0.5625:0.5 -0.5625:2.5))
  myWire(cv list( 0.75:0.5  0.5625:0.5  0.5625:2.5))

  ; --- VSS RAIL (bottom, y=-1.5) ---
  myWire(cv list(-0.75:-1.5 3.0:-1.5) "VSS" 1.5:-1.5)
  myWire(cv list(-0.75:-0.9375 -0.75:-1.5))
  myWire(cv list( 0.75:-0.9375  0.75:-1.5))
  myWire(cv list( 3.00:-0.9375  3.00:-1.5))
  ; Body ties to VSS for NMOS (M3, M4, M6) + Rz.B
  myWire(cv list(-0.75:-0.75 -0.9375:-0.75 -0.9375:-0.9375 -0.75:-0.9375))
  myWire(cv list( 0.75:-0.75  0.9375:-0.75  0.9375:-0.9375  0.75:-0.9375))
  myWire(cv list( 3.00:-0.75  3.1875:-0.75  3.1875:-0.9375  3.00:-0.9375))
  myWire(cv list( 2.4375:0.125 2.4375:-1.5))

  ; --- IBIAS (M8 diode -> M5.G -> M7.G) ---
  myWire(cv list(-3.0625:1.5 -2.25:1.5) "IBIAS" -2.625:1.5)
  myWire(cv list(-2.25:1.5 -2.25:1.125 2.5625:1.125))
  myWire(cv list(-2.0:1.3125 -2.0:1.125))
  myWire(cv list(-0.4375:1.125 -0.4375:1.5 -0.25:1.5))
  myWire(cv list( 2.5625:1.125  2.5625:1.5  2.75:1.5))

  ; --- VTAIL (M5.D -> M1.S & M2.S) ---
  myWire(cv list(0.0:1.3125 0.0:0.875) "VTAIL" 0.0:1.0)
  myWire(cv list(-0.75:0.6875 -0.75:0.875 0.75:0.875 0.75:0.6875))

  ; --- INPUTS (VINN -> M1.G, VINP -> M2.G) ---
  myWire(cv list(-1.8125:0.5 -1.0:0.5) "VINN" -1.375:0.5)
  myWire(cv list( 1.0:0.5  1.5625:0.5) "VINP"  1.25:0.5)

  ; --- N1 (M1.D -> M3.D -> M3.G diode -> M4.G) ---
  myWire(cv list(-0.75:0.3125 -0.75:-0.5625) "N1" -0.75:-0.125)
  myWire(cv list(-0.5:-0.75 0.5:-0.75))
  myWire(cv list(-0.5:-0.75 -0.5:-0.375 -0.75:-0.375))

  ; --- N2 (M2.D -> M4.D -> Cc.PLUS & M6.G) ---
  myWire(cv list(0.75:0.3125 0.75:-0.5625) "N2" 0.75:-0.0625)
  myWire(cv list(0.75:0.25 1.625:0.25))
  myWire(cv list(0.75:-0.1875 2.0:-0.1875 2.0:-0.75 2.75:-0.75))

  ; --- NZ (Cc.MINUS -> Rz.MINUS) ---
  myWire(cv list(2.0:0.25 2.25:0.25) "NZ" 2.125:0.25)

  ; --- VOUT (M7.D -> M6.D -> Rz.PLUS -> VOUT pin) ---
  myWire(cv list(3.0:1.3125 3.0:-0.5625) "VOUT" 3.0:0.75)
  myWire(cv list(2.625:0.25 3.6875:0.25))

  schCheck(cv)
  dbSave(cv)
  dbClose(cv)
  dbClose(mPmos)
  dbClose(mNmos)
  dbClose(mCap)
  dbClose(mRes)

  ; ==========================================================
  ; 3) REAL-WIRED TESTBENCH: OpAmp_90nm/opamp_2stage_tb
  ; ==========================================================
  mOp   = dbOpenCellViewByType(libName "opamp_2stage" "symbol" "schematicSymbol" "r")
  mVdc  = dbOpenCellViewByType("analogLib" "vdc"    "symbol" "schematicSymbol" "r")
  mVpl  = dbOpenCellViewByType("analogLib" "vpulse" "symbol" "schematicSymbol" "r")
  mIdc  = dbOpenCellViewByType("analogLib" "idc"    "symbol" "schematicSymbol" "r")
  mACap = dbOpenCellViewByType("analogLib" "cap"    "symbol" "schematicSymbol" "r")
  mInd  = dbOpenCellViewByType("analogLib" "ind"    "symbol" "schematicSymbol" "r")
  mGnd  = dbOpenCellViewByType("analogLib" "gnd"    "symbol" "schematicSymbol" "r")

  let((tb I0 V0 I1 V1 L0 C0 C1 G_v0 G_i1 G_v1 G_c0 G_c1 G_vss)
    tb = dbOpenCellViewByType(libName "opamp_2stage_tb" "schematic" "schematic" "w")
    I0 = dbCreateInst(tb mOp "I0" 0.0:0.0 "R0")
    ; Pins: VINP=(-0.5, 0.25), VINN=(-0.5, -0.25), IBIAS=(-0.25, -0.5), VOUT=(0.625, 0.0), VDD=(0.0, 0.5), VSS=(0.0, -0.5)

    V0 = dbCreateInst(tb mVdc "V0" -2.0:1.25 "R0")  mySetInstProp(V0 "vdc" "1.2")
    V1 = dbCreateInst(tb mVdc "V1" -2.0:0.25 "R0")  mySetInstProp(V1 "vdc" "0.6") mySetInstProp(V1 "acm" "1")
    I1 = dbCreateInst(tb mIdc "I1" -1.0:-0.75 "R0") mySetInstProp(I1 "idc" "20u")
    C0 = dbCreateInst(tb mACap "C0" -1.5:-0.25 "R0") mySetInstProp(C0 "c" "1G")
    L0 = dbCreateInst(tb mInd "L0"  0.25:-1.25 "R90") mySetInstProp(L0 "l" "1G")
    ; L0 R90: PLUS=(0.25, -1.25), MINUS=(0.625, -1.25)
    C1 = dbCreateInst(tb mACap "C1" 1.5:0.0 "R0")   mySetInstProp(C1 "c" "2p")

    ; Ground symbols cleanly under each grounded node
    G_v0  = dbCreateInst(tb mGnd "G0" -2.0:0.75  "R0")
    G_v1  = dbCreateInst(tb mGnd "G1" -2.0:-0.25 "R0")
    G_c0  = dbCreateInst(tb mGnd "G2" -1.5:-0.75 "R0")
    G_i1  = dbCreateInst(tb mGnd "G3" -1.0:-1.25 "R0")
    G_vss = dbCreateInst(tb mGnd "G4"  0.0:-0.75 "R0")
    G_c1  = dbCreateInst(tb mGnd "G5"  1.5:-0.5  "R0")

    ; Real orthogonal wires
    myWire(tb list(-2.0:1.25 -2.0:1.5 0.0:1.5 0.0:0.5) "VDD" -1.0:1.5)
    myWire(tb list(-2.0:0.875 -2.0:0.75))
    myWire(tb list(-2.0:0.25 -0.5:0.25) "VINP" -1.25:0.25)
    myWire(tb list(-2.0:-0.125 -2.0:-0.25))
    myWire(tb list(-1.5:-0.25 -0.5:-0.25) "VINN" -1.0:-0.25)
    myWire(tb list(-1.5:-0.625 -1.5:-0.75))
    myWire(tb list(-1.0:-0.75 -1.0:-0.625 -0.25:-0.625 -0.25:-0.5) "IBIAS" -0.625:-0.625)
    myWire(tb list(-1.0:-1.125 -1.0:-1.25))
    myWire(tb list(0.0:-0.5 0.0:-0.75))
    myWire(tb list(0.625:0.0 1.5:0.0) "VOUT" 1.0:0.0)
    myWire(tb list(1.5:-0.375 1.5:-0.5))
    ; Feedback inductor L0 from VOUT back under op-amp to VINN
    myWire(tb list(1.0:0.0 1.0:-1.25 0.625:-1.25))
    myWire(tb list(0.25:-1.25 -0.625:-1.25 -0.625:-0.25 -0.5:-0.25))

    schCheck(tb)
    dbSave(tb)
    dbClose(tb)
  )

  ; ==========================================================
  ; 4) REAL-WIRED TRANSIENT TESTBENCH: OpAmp_90nm/opamp_2stage_tran_tb
  ; ==========================================================
  let((tb2 I0t V0t V1t I1t C1t G0t G1t G2t G3t G4t)
    tb2 = dbOpenCellViewByType(libName "opamp_2stage_tran_tb" "schematic" "schematic" "w")
    I0t = dbCreateInst(tb2 mOp "I0" 0.0:0.0 "R0")
    V0t = dbCreateInst(tb2 mVdc "V0" -1.75:1.25 "R0")
    mySetInstProp(V0t "vdc" "1.2")
    mySetInstProp(V0t "acm" "")
    V1t = dbCreateInst(tb2 mVpl "V1" -1.75:0.25 "R0")
    mySetInstProp(V1t "v1" "0.4")
    mySetInstProp(V1t "v2" "0.8")
    mySetInstProp(V1t "td" "200n")
    mySetInstProp(V1t "tr" "1n")
    mySetInstProp(V1t "tf" "1n")
    mySetInstProp(V1t "pw" "1u")
    mySetInstProp(V1t "per" "2u")
    I1t = dbCreateInst(tb2 mIdc "I1" -1.0:-0.75 "R0")
    mySetInstProp(I1t "idc" "20u")
    C1t = dbCreateInst(tb2 mACap "C1" 1.5:0.0 "R0")
    mySetInstProp(C1t "c" "2p")

    G0t = dbCreateInst(tb2 mGnd "G0" -1.75:0.75  "R0")
    G1t = dbCreateInst(tb2 mGnd "G1" -1.75:-0.25 "R0")
    G2t = dbCreateInst(tb2 mGnd "G2" -1.0:-1.25  "R0")
    G3t = dbCreateInst(tb2 mGnd "G3"  0.0:-0.75  "R0")
    G4t = dbCreateInst(tb2 mGnd "G4"  1.5:-0.5   "R0")

    ; Real orthogonal wires
    myWire(tb2 list(-1.75:1.25 -1.75:1.5 0.0:1.5 0.0:0.5) "VDD" -0.875:1.5)
    myWire(tb2 list(-1.75:0.875 -1.75:0.75))
    myWire(tb2 list(-1.75:0.25 -0.5:0.25) "VINP" -1.125:0.25)
    myWire(tb2 list(-1.75:-0.125 -1.75:-0.25))
    myWire(tb2 list(-1.0:-0.75 -1.0:-0.625 -0.25:-0.625 -0.25:-0.5) "IBIAS" -0.625:-0.625)
    myWire(tb2 list(-1.0:-1.125 -1.0:-1.25))
    myWire(tb2 list(0.0:-0.5 0.0:-0.75))
    myWire(tb2 list(0.625:0.0 1.5:0.0) "VOUT" 1.0:0.0)
    myWire(tb2 list(1.5:-0.375 1.5:-0.5))
    ; Unity-gain feedback wire from VOUT directly back to VINN!
    myWire(tb2 list(1.0:0.0 1.0:-1.0 -0.625:-1.0 -0.625:-0.25 -0.5:-0.25))

    schCheck(tb2)
    dbSave(tb2)
    dbClose(tb2)
  )

  dbClose(mOp) dbClose(mVdc) dbClose(mVpl) dbClose(mIdc) dbClose(mACap) dbClose(mInd) dbClose(mGnd)
  printf("REDRAW_ALL_REAL_WIRES_DONE\n")
)
exit()
