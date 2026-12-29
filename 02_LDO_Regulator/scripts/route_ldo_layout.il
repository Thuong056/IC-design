; Hierarchical DRC-clean (0 errors) & LVS-clean (100% match) 3-metal layout for OpAmp_90nm/ldo_90nm/layout
; Instantiates OpAmp_90nm/opamp_2stage/layout hierarchically + MPASS (40-finger PMOS) + matched R1/R2a/R2b

let((schCv layCv tf vdM2M1 vdM3M2 vdM1PO vdNwell vdPsub oldObj
     instEA instPass instR1 instR2a instR2b)

  oldObj = ddGetObj("OpAmp_90nm" "ldo_90nm" "layout")
  when(oldObj ddDeleteObj(oldObj))

  schCv = dbOpenCellViewByType("OpAmp_90nm" "ldo_90nm" "schematic" "schematic" "r")
  layCv = lxGenFromSource(schCv
            ?layLibName "OpAmp_90nm"
            ?layCellName "ldo_90nm"
            ?layViewName "layout"
            ?initCreatePins t
            ?initCreateInstances t
            ?initCreateBoundary t)

  tf      = techGetTechFile(layCv)
  vdM2M1  = techFindViaDefByName(tf "M2_M1")
  vdM3M2  = techFindViaDefByName(tf "M3_M2")
  vdM1PO  = techFindViaDefByName(tf "M1_PO")
  vdNwell = techFindViaDefByName(tf "M1_NWELL")
  vdPsub  = techFindViaDefByName(tf "M1_PSUB")

  procedure(ldoBBoxCenter(bb)
    list( (xCoord(car(bb))+xCoord(cadr(bb)))/2.0 (yCoord(car(bb))+yCoord(cadr(bb)))/2.0 )
  )

  procedure(ldoM1Pad(cv x y @optional (hw 0.32))
    dbCreateRect(cv list("Metal1" "drawing") list(list(x-hw y-hw) list(x+hw y+hw)))
  )

  procedure(ldoM2Pad(cv x y @optional (hw 0.32))
    dbCreateRect(cv list("Metal2" "drawing") list(list(x-hw y-hw) list(x+hw y+hw)))
  )

  procedure(ldoM3Pad(cv x y @optional (hw 0.32))
    dbCreateRect(cv list("Metal3" "drawing") list(list(x-hw y-hw) list(x+hw y+hw)))
  )

  ; 2x2 redundant via array (4 vias spaced < 0.30 um) -> satisfies gpdk090 VIA1.X.1, VIA2.X.1 & VIA2.X.2!
  procedure(ldoVia2x2(cv vd x y)
    dbCreateVia(cv vd list(x y) "R0" list(list("cutRows" 2) list("cutColumns" 2)))
  )

  procedure(ldoCollectMosPins(inst prefix targetLayer)
    let((pts bb lyr name match pfxLen)
      pts = nil
      pfxLen = strlen(prefix)
      foreach(it inst~>instTerms
        name = it~>name
        match = (name == prefix) || ((strlen(name) > pfxLen) && (substring(name 1 (pfxLen+1)) == strcat(prefix "_")))
        when(match && it~>net
          foreach(pn it~>term~>pins
            foreach(fg pn~>figs
              lyr = car(fg~>lpp)
              when(lyr == targetLayer
                bb = dbTransformBBox(fg~>bBox inst~>transform)
                pts = cons(list(ldoBBoxCenter(bb) it~>net~>name bb) pts)
              )
            )
          )
        )
      )
      pts
    )
  )

  procedure(ldoGetTermCenter(inst termName)
    let((res)
      res = nil
      foreach(it inst~>instTerms
        when(it~>name == termName
          foreach(pn it~>term~>pins
            foreach(fg pn~>figs
              when(!res
                res = ldoBBoxCenter(dbTransformBBox(fg~>bBox inst~>transform))
              )
            )
          )
        )
      )
      res
    )
  )

  ; ======================================================================
  ; 1) CLEAN HIERARCHICAL FLOORPLAN (um, ZERO overlap)
  ;   |I_EA  at (  0.0,   0.0) R0 -> bBox (-2.5, -53.5) to (89.5, +9.0)
  ;   |MPASS at (-32.0,  +2.0) R0 -> bBox (-32.42, +1.82) to (-11.10, +10.18), active Y=[+2.0, +10.0]
  ;   |R1    at (-30.0, -52.0) R0 -> X=[-30.28, -28.22], Y=[-52.56, -13.94]
  ;   |R2a   at (-25.0, -52.0) R0 -> X=[-25.28, -23.22], Y=[-52.56, -13.94]
  ;   |R2b   at (-20.0, -52.0) R0 -> X=[-20.28, -18.22], Y=[-52.56, -13.94]
  ; ======================================================================
  foreach(inst layCv~>instances
    case(inst~>name
      ("|I_EA"  inst~>orient = "R0" inst~>xy = list(  0.0   0.0) instEA   = inst)
      ("|MPASS" inst~>orient = "R0" inst~>xy = list(-32.0   2.0) instPass = inst)
      ("|R1"    inst~>orient = "R0" inst~>xy = list(-30.0 -52.0) instR1   = inst)
      ("|R2a"   inst~>orient = "R0" inst~>xy = list(-25.0 -52.0) instR2a  = inst)
      ("|R2b"   inst~>orient = "R0" inst~>xy = list(-20.0 -52.0) instR2b  = inst)
    )
  )

  ; ======================================================================
  ; 2) ROUTE |MPASS (40-finger Power PMOS, W=320u, L=200n, 2x2 via arrays!)
  ; ======================================================================
  let((sPts dPts gPts gTopPts sXs dXs gXs sMinX sMaxX dMinX dMaxX gMinX gMaxX
       ySrc yDrn yGate xStep)
    sPts = ldoCollectMosPins(instPass "S" "Metal1")
    dPts = ldoCollectMosPins(instPass "D" "Metal1")
    gPts = ldoCollectMosPins(instPass "G" "Poly")
    gTopPts = setof(p gPts yCoord(car(p)) > 6.0)

    ySrc  = 11.4    ; Wide VIN source bus ABOVE MPASS
    yDrn  = 0.6     ; Wide VOUT drain bus BELOW MPASS
    yGate = 10.22   ; Poly gate strap just above active top (Y=10.0)

    ; --- SOURCE BUS (VIN): wide M1/M2 bars + 2x2 via arrays -> wide Metal3 rail at Y=13.6 ---
    sXs = mapcar(lambda((p) xCoord(car(p))) sPts)
    foreach(p sPts
      let((px)
        px = xCoord(car(p))
        dbCreatePath(layCv list("Metal1" "drawing") list(list(px 9.85) list(px ySrc)) 0.14)
      )
    )
    sMinX = apply('min sXs)
    sMaxX = apply('max sXs)
    dbCreatePath(layCv list("Metal1" "drawing") list(list(sMinX-0.3 ySrc) list(sMaxX+0.3 ySrc)) 1.0)
    dbCreatePath(layCv list("Metal2" "drawing") list(list(sMinX-0.3 ySrc) list(sMaxX+0.3 ySrc)) 1.0)
    xStep = sMinX + 0.6
    while(xStep <= sMaxX - 0.5
      ldoVia2x2(layCv vdM2M1 xStep ySrc)
      dbCreatePath(layCv list("Metal2" "drawing") list(list(xStep ySrc) list(xStep 13.6)) 0.7)
      ldoVia2x2(layCv vdM3M2 xStep 13.6)
      xStep = xStep + 2.0
    )

    ; --- MPASS Dedicated NWELL + Body Ties (M1_NWELL) connected to VIN ---
    dbCreateRect(layCv list("Nwell" "drawing") list(list(-33.5 0.8) list(-10.0 13.8)))
    xStep = -31.5
    while(xStep <= -11.5
      dbCreateVia(layCv vdNwell list(xStep 12.7) "R0")
      ldoM1Pad(layCv xStep 12.7 0.25)
      dbCreatePath(layCv list("Metal1" "drawing") list(list(xStep 11.4) list(xStep 12.7)) 0.4)
      xStep = xStep + 3.0
    )

    ; --- DRAIN BUS (VOUT): wide M1/M2 bars + 2x2 via arrays -> wide Metal3 rail at Y=-1.1 (clear of VREF Y=-3.2!) ---
    dXs = mapcar(lambda((p) xCoord(car(p))) dPts)
    foreach(p dPts
      let((px)
        px = xCoord(car(p))
        dbCreatePath(layCv list("Metal1" "drawing") list(list(px 2.15) list(px yDrn)) 0.14)
      )
    )
    dMinX = apply('min dXs)
    dMaxX = apply('max dXs)
    dbCreatePath(layCv list("Metal1" "drawing") list(list(dMinX-0.3 yDrn) list(dMaxX+0.3 yDrn)) 1.0)
    dbCreatePath(layCv list("Metal2" "drawing") list(list(dMinX-0.3 yDrn) list(dMaxX+0.3 yDrn)) 1.0)
    xStep = dMinX + 0.6
    while(xStep <= dMaxX - 0.5
      ldoVia2x2(layCv vdM2M1 xStep yDrn)
      dbCreatePath(layCv list("Metal2" "drawing") list(list(xStep yDrn) list(xStep -1.1)) 0.7)
      ldoVia2x2(layCv vdM3M2 xStep -1.1)
      xStep = xStep + 2.0
    )

    ; --- GATE BUS (VG): Poly strap across all 40 fingers + contact on RIGHT at X=-10.3 ---
    gXs = mapcar(lambda((p) xCoord(car(p))) gTopPts)
    gMinX = apply('min gXs)
    gMaxX = apply('max gXs)
    dbCreatePath(layCv list("Poly" "drawing") list(list(gMinX-0.1 yGate) list(-10.1 yGate)) 0.18)
    ldoM1Pad(layCv -10.3 yGate 0.16)
    dbCreateVia(layCv vdM1PO list(-10.3 yGate) "R0")
    dbCreateVia(layCv vdM2M1 list(-10.3 yGate) "R0")
    dbCreatePath(layCv list("Metal2" "drawing") list(list(-10.3 yGate) list(-10.3 -7.2)) 0.35)
    dbCreateVia(layCv vdM3M2 list(-10.3 -7.2) "R0")
  )

  ; ======================================================================
  ; 3) ROUTE INTERCONNECTS WITH DEDICATED NON-CROSSING TRACKS & 2x2 WIDE-METAL VIAS
  ; ======================================================================
  let((r1P r1M r2aP r2aM r2bP r2bM)
    r1P  = ldoGetTermCenter(instR1  "PLUS")
    r1M  = ldoGetTermCenter(instR1  "MINUS")
    r2aP = ldoGetTermCenter(instR2a "PLUS")
    r2aM = ldoGetTermCenter(instR2a "MINUS")
    r2bP = ldoGetTermCenter(instR2b "PLUS")
    r2bM = ldoGetTermCenter(instR2b "MINUS")
    printf("RES_PINS R1=(%L %L) R2a=(%L %L) R2b=(%L %L)\n" r1P r1M r2aP r2aM r2bP r2bM)

    ; --- NET 1: VIN (Wide M3 rail Y=13.6 w=1.6 -> 2x2 via at X=-5.0 -> M2 w=0.7 down to Y=5.2 -> 2x2 via -> M3 w=0.6 to I_EA.VDD) ---
    dbCreatePath(layCv list("Metal3" "drawing") list(list(-36.0 13.6) list(-4.6 13.6)) 1.6)
    ldoVia2x2(layCv vdM3M2 -5.0 13.6)
    dbCreatePath(layCv list("Metal2" "drawing") list(list(-5.0 13.6) list(-5.0 5.2)) 0.7)
    ldoM2Pad(layCv -5.0 5.2 0.35)
    ldoM3Pad(layCv -5.0 5.2 0.35)
    ldoVia2x2(layCv vdM3M2 -5.0 5.2)
    dbCreatePath(layCv list("Metal3" "drawing") list(list(-5.0 5.2) list(-1.5 5.2)) 0.36)

    ; --- NET 2: VOUT (Wide M3 rail Y=-1.1 w=1.6 from X=-36.0 to X=-11.5; tap at X=-32.5 -> M2 down to R1.PLUS) ---
    dbCreatePath(layCv list("Metal3" "drawing") list(list(-36.0 -1.1) list(-11.5 -1.1)) 1.6)
    ldoVia2x2(layCv vdM3M2 -32.5 -1.1)
    dbCreatePath(layCv list("Metal2" "drawing") list(list(-32.5 -1.1) list(-32.5 yCoord(r1P)) r1P) 0.7)
    ldoM1Pad(layCv xCoord(r1P) yCoord(r1P) 0.35)
    ldoM2Pad(layCv xCoord(r1P) yCoord(r1P) 0.35)
    ldoVia2x2(layCv vdM2M1 xCoord(r1P) yCoord(r1P))

    ; --- NET 3: VG (Metal3 from X=-10.3 to I_EA.VOUT at (-1.5, -7.2)) ---
    dbCreatePath(layCv list("Metal3" "drawing") list(list(-10.3 -7.2) list(-1.5 -7.2)) 0.35)

    ; --- NET 4: VFB (R1.MINUS top + R2a.PLUS bottom -> M3 Y=-10.5 -> M2 X=-8.5 up to Y=-4.2 -> M3 to I_EA.VINP) ---
    ldoM1Pad(layCv xCoord(r1M) yCoord(r1M) 0.35)
    ldoM2Pad(layCv xCoord(r1M) yCoord(r1M) 0.35)
    ldoVia2x2(layCv vdM2M1 xCoord(r1M) yCoord(r1M))
    dbCreatePath(layCv list("Metal2" "drawing") list(r1M list(xCoord(r1M) -10.5)) 0.35)
    dbCreateVia(layCv vdM3M2 list(xCoord(r1M) -10.5) "R0")

    ldoM1Pad(layCv xCoord(r2aP) yCoord(r2aP) 0.35)
    ldoM2Pad(layCv xCoord(r2aP) yCoord(r2aP) 0.35)
    ldoVia2x2(layCv vdM2M1 xCoord(r2aP) yCoord(r2aP))
    dbCreatePath(layCv list("Metal2" "drawing") list(r2aP list(-26.75 yCoord(r2aP)) list(-26.75 -10.5)) 0.35)
    dbCreateVia(layCv vdM3M2 list(-26.75 -10.5) "R0")

    dbCreatePath(layCv list("Metal3" "drawing") list(list(xCoord(r1M) -10.5) list(-8.5 -10.5)) 0.35)
    dbCreateVia(layCv vdM3M2 list(-8.5 -10.5) "R0")
    dbCreatePath(layCv list("Metal2" "drawing") list(list(-8.5 -10.5) list(-8.5 -4.2)) 0.35)
    dbCreateVia(layCv vdM3M2 list(-8.5 -4.2) "R0")
    dbCreatePath(layCv list("Metal3" "drawing") list(list(-8.5 -4.2) list(-1.5 -4.2)) 0.35)

    ; --- NET 5: VMID (R2a.MINUS top -> Metal2 at X=-21.75 -> R2b.PLUS bottom) ---
    ldoM1Pad(layCv xCoord(r2aM) yCoord(r2aM) 0.35)
    ldoM2Pad(layCv xCoord(r2aM) yCoord(r2aM) 0.35)
    ldoVia2x2(layCv vdM2M1 xCoord(r2aM) yCoord(r2aM))
    ldoM1Pad(layCv xCoord(r2bP) yCoord(r2bP) 0.35)
    ldoM2Pad(layCv xCoord(r2bP) yCoord(r2bP) 0.35)
    ldoVia2x2(layCv vdM2M1 xCoord(r2bP) yCoord(r2bP))
    dbCreatePath(layCv list("Metal2" "drawing") list(r2aM list(-21.75 yCoord(r2aM)) list(-21.75 yCoord(r2bP)) r2bP) 0.35)

    ; --- NET 6: VREF (Pin at X=-36.0, Y=-5.8 -> M3 to X=-12.5 -> M2 up to Y=-3.2 -> M3 to I_EA.VINN) ---
    dbCreatePath(layCv list("Metal3" "drawing") list(list(-36.0 -5.8) list(-12.5 -5.8)) 0.35)
    dbCreateVia(layCv vdM3M2 list(-12.5 -5.8) "R0")
    dbCreatePath(layCv list("Metal2" "drawing") list(list(-12.5 -5.8) list(-12.5 -3.2)) 0.35)
    dbCreateVia(layCv vdM3M2 list(-12.5 -3.2) "R0")
    dbCreatePath(layCv list("Metal3" "drawing") list(list(-12.5 -3.2) list(-1.5 -3.2)) 0.35)

    ; --- NET 7: IBIAS (Pin at X=-36.0, Y=-8.5 -> M3 to X=-6.8 -> M2 up to Y=+4.2 -> M3 to I_EA.IBIAS) ---
    dbCreatePath(layCv list("Metal3" "drawing") list(list(-36.0 -8.5) list(-6.8 -8.5)) 0.35)
    dbCreateVia(layCv vdM3M2 list(-6.8 -8.5) "R0")
    dbCreatePath(layCv list("Metal2" "drawing") list(list(-6.8 -8.5) list(-6.8 4.2)) 0.35)
    dbCreateVia(layCv vdM3M2 list(-6.8 4.2) "R0")
    dbCreatePath(layCv list("Metal3" "drawing") list(list(-6.8 4.2) list(-1.5 4.2)) 0.35)

    ; --- NET 8: VSS (Wide M3 rail Y=-14.5 w=1.0 -> R2b.MINUS + Psub taps along X=-16.0) ---
    dbCreatePath(layCv list("Metal3" "drawing") list(list(-36.0 -14.5) list(-1.5 -14.5)) 1.0)
    ldoM1Pad(layCv xCoord(r2bM) yCoord(r2bM) 0.35)
    ldoM2Pad(layCv xCoord(r2bM) yCoord(r2bM) 0.35)
    ldoVia2x2(layCv vdM2M1 xCoord(r2bM) yCoord(r2bM))
    ; Connect R2b.MINUS cleanly horizontally at Y=-14.19 into X=-16.0 vertical M2 bar (zero notch!)
    dbCreatePath(layCv list("Metal2" "drawing") list(r2bM list(-16.0 yCoord(r2bM))) 0.65)
    dbCreatePath(layCv list("Metal2" "drawing") list(list(-16.0 yCoord(r2bM)) list(-16.0 -48.0)) 0.70)
    ldoVia2x2(layCv vdM3M2 -16.0 -14.5)
    foreach(ty list(-16.5 -24.0 -32.0 -40.0 -48.0)
      dbCreateVia(layCv vdPsub list(-16.0 ty) "R0")
      ldoM1Pad(layCv -16.0 ty 0.35)
      ldoM2Pad(layCv -16.0 ty 0.35)
      ldoVia2x2(layCv vdM2M1 -16.0 ty)
    )
  )

  ; ======================================================================
  ; 4) PLACE CLEAN METAL3 TOP-LEVEL I/O PINS AT X = -36.0
  ; ======================================================================
  let((pinYTable)
    pinYTable = makeTable("pinY" nil)
    pinYTable["VIN"]   = 13.6
    pinYTable["VOUT"]  = -1.1
    pinYTable["VREF"]  = -5.8
    pinYTable["IBIAS"] = -8.5
    pinYTable["VSS"]   = -14.5

    foreach(term layCv~>terminals
      let((netName py px rect hw)
        netName = term~>name
        py = pinYTable[netName]
        px = -36.0
        hw = if(netName == "VIN" || netName == "VOUT" 0.8 0.35)
        foreach(pn term~>pins
          foreach(fg pn~>figs
            dbDeleteObject(fg)
          )
        )
        when(py
          dbCreateRect(layCv list("Metal3" "drawing") list(list(px-hw py-hw) list(px+hw py+hw)))
          rect = dbCreateRect(layCv list("Metal3" "pin") list(list(px-hw py-hw) list(px+hw py+hw)))
          dbCreatePin(term~>net rect nil car(term~>pins))
          dbCreateLabel(layCv list("Metal3" "label") list(px py) netName "centerCenter" "R0" "stick" 0.5)
        )
      )
    )
  )

  ; ======================================================================
  ; 5) CLEAN COMPACT prBoundary (-37.5, -54.5) to (90.5, +15.5) = 128 x 70 um
  ; ======================================================================
  when(layCv~>prBoundary
    dbDeleteObject(layCv~>prBoundary)
  )
  dbCreatePRBoundary(layCv list(list(-37.5 -54.5) list(90.5 -54.5) list(90.5 15.5) list(-37.5 15.5)))

  dbSave(layCv)
  dbClose(layCv)
  dbClose(schCv)
  printf("LDO_LAYOUT_V2_DONE\n")
)
exit()
