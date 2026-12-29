; Clean DRC-clean & LVS-clean 3-metal layout for OpAmp_90nm/opamp_2stage/layout (v5)
let((schCv layCv tf vdM2M1 vdM3M2 vdM1PO vdNwell vdPsub
     netTracks netPts mosList oldObj)

  oldObj = ddGetObj("OpAmp_90nm" "opamp_2stage" "layout")
  when(oldObj
    ddDeleteObj(oldObj)
  )

  schCv = dbOpenCellViewByType("OpAmp_90nm" "opamp_2stage" "schematic" "schematic" "r")
  layCv = lxGenFromSource(schCv ?layLibName "OpAmp_90nm" ?layCellName "opamp_2stage" ?layViewName "layout" ?initCreatePins t ?initCreateInstances t ?initCreateBoundary t)
  tf = techGetTechFile(layCv)
  vdM2M1  = techFindViaDefByName(tf "M2_M1")
  vdM3M2  = techFindViaDefByName(tf "M3_M2")
  vdM1PO  = techFindViaDefByName(tf "M1_PO")
  vdNwell = techFindViaDefByName(tf "M1_NWELL")
  vdPsub  = techFindViaDefByName(tf "M1_PSUB")

  procedure(myBBoxCenter(bb)
    list( (xCoord(car(bb))+xCoord(cadr(bb)))/2.0 (yCoord(car(bb))+yCoord(cadr(bb)))/2.0 )
  )

  procedure(myM1Pad(cv x y)
    dbCreateRect(cv list("Metal1" "drawing") list(list(x-0.16 y-0.16) list(x+0.16 y+0.16)))
  )

  procedure(myCollectPinCenters(inst prefix targetLayer)
    let((pts bb lyr name match pfxLen)
      pts = nil
      pfxLen = strlen(prefix)
      foreach(it inst~>instTerms
        name = it~>name
        match = (name == prefix) || ((strlen(name) > pfxLen) && (substring(name 1 (pfxLen+1)) == strcat(prefix "_")))
        when(match && it~>net
          foreach(pin it~>term~>pins
            foreach(fig pin~>figs
              lyr = car(fig~>lpp)
              when(lyr == targetLayer
                bb = dbTransformBBox(fig~>bBox inst~>transform)
                pts = cons(list(myBBoxCenter(bb) it~>net~>name bb) pts)
              )
            )
          )
        )
      )
      pts
    )
  )

  procedure(myDropM2ToM3(cv vdM3M2 netTracks netPts netName x y)
    let((ty)
      ty = netTracks[netName]
      when(ty
        printf("DROP net=%s x=%.3f y=%.3f -> ty=%.3f\n" netName x y ty)
        when(abs(y - ty) > 0.01
          dbCreatePath(cv list("Metal2" "drawing") list(list(x y) list(x ty)) 0.24)
        )
        dbCreateVia(cv vdM3M2 list(x ty) "R0")
        netPts[netName] = cons(x netPts[netName])
      )
    )
  )

  ; Non-overlapping floorplan (um) - all MOS orient R0
  ; Note: |Cc moved right to xy=(88.0 -52.0) so PLUS Metal3 vertical (x=57.6) is far from |Rz MINUS (x=49.69)!
  foreach(inst layCv~>instances
    case(inst~>name
      ("|M8" inst~>orient = "R0"  inst~>xy = list(2.0  0.0))
      ("|M5" inst~>orient = "R0"  inst~>xy = list(8.0  0.0))
      ("|M1" inst~>orient = "R0"  inst~>xy = list(16.0 0.0))
      ("|M2" inst~>orient = "R0"  inst~>xy = list(25.0 0.0))
      ("|M7" inst~>orient = "R0"  inst~>xy = list(34.0 0.0))
      ("|M3" inst~>orient = "R0"  inst~>xy = list(16.0 -11.0))
      ("|M4" inst~>orient = "R0"  inst~>xy = list(25.0 -11.0))
      ("|M6" inst~>orient = "R0"  inst~>xy = list(34.0 -11.0))
      ("|Rz" inst~>orient = "R90" inst~>xy = list(68.0 7.0))
      ("|Cc" inst~>orient = "R90" inst~>xy = list(88.0 -52.0))
    )
  )

  ; Dedicated Metal3 horizontal tracks (Y)
  netTracks = makeTable("netTracks" nil)
  netTracks["VDD"]   = 5.2
  netTracks["IBIAS"] = 4.2
  netTracks["VTAIL"] = -2.2
  netTracks["VINN"]  = -3.2
  netTracks["VINP"]  = -4.2
  netTracks["N1"]    = -5.2
  netTracks["N2"]    = -6.2
  netTracks["VOUT"]  = -7.2
  netTracks["NZ"]    = -8.2
  netTracks["VSS"]   = -14.5

  netPts = makeTable("netPts" nil)

  mosList = list("|M8" "|M5" "|M1" "|M2" "|M7" "|M3" "|M4" "|M6")
  foreach(inst layCv~>instances
    when(member(inst~>name mosList)
      let((sPts dPts gPts sNet dNet gNet
           isPmos yBot yTop ySrc yDrn yGate
           sXs dXs gXs gTopPts
           sTapX dTapX gTapX sMinX sMaxX dMinX dMaxX gMinX gMaxX)

        isPmos = (inst~>cellName == "pmos1v")
        yBot = if(isPmos 0.0 -11.0)
        yTop = if(isPmos 2.0 -10.0)
        ySrc  = yTop + 0.65
        yDrn  = yBot - 0.65
        yGate = yTop + 0.20

        sPts = myCollectPinCenters(inst "S" "Metal1")
        dPts = myCollectPinCenters(inst "D" "Metal1")
        gPts = myCollectPinCenters(inst "G" "Poly")
        gTopPts = setof(p gPts yCoord(car(p)) > (yBot + yTop)/2.0)

        ; ---- SOURCE BUS (Metal1) ----
        when(sPts
          sNet = cadr(car(sPts))
          sXs = mapcar(lambda((p) xCoord(car(p))) sPts)
          foreach(p sPts
            let((px)
              px = xCoord(car(p))
              dbCreatePath(layCv list("Metal1" "drawing") list(list(px yTop-0.1) list(px ySrc)) 0.14)
            )
          )
          sMinX = apply('min sXs)
          sMaxX = apply('max sXs)
          when(sMaxX > sMinX
            dbCreatePath(layCv list("Metal1" "drawing") list(list(sMinX ySrc) list(sMaxX ySrc)) 0.24)
          )
          sTapX = sMinX
          myM1Pad(layCv sTapX ySrc)
          dbCreateVia(layCv vdM2M1 list(sTapX ySrc) "R0")
          myDropM2ToM3(layCv vdM3M2 netTracks netPts sNet sTapX ySrc)
        )

        ; ---- DRAIN BUS (Metal1) ----
        when(dPts
          dNet = cadr(car(dPts))
          dXs = mapcar(lambda((p) xCoord(car(p))) dPts)
          foreach(p dPts
            let((px)
              px = xCoord(car(p))
              dbCreatePath(layCv list("Metal1" "drawing") list(list(px yBot+0.1) list(px yDrn)) 0.14)
            )
          )
          dMinX = apply('min dXs)
          dMaxX = apply('max dXs)
          when(dMaxX > dMinX
            dbCreatePath(layCv list("Metal1" "drawing") list(list(dMinX yDrn) list(dMaxX yDrn)) 0.24)
          )
          dTapX = dMinX
          myM1Pad(layCv dTapX yDrn)
          dbCreateVia(layCv vdM2M1 list(dTapX yDrn) "R0")
          myDropM2ToM3(layCv vdM3M2 netTracks netPts dNet dTapX yDrn)
        )

        ; ---- GATE BUS (Poly) + tap to LEFT of transistor ----
        when(gTopPts
          gNet = cadr(car(gTopPts))
          gXs = mapcar(lambda((p) xCoord(car(p))) gTopPts)
          gMinX = apply('min gXs)
          gMaxX = apply('max gXs)
          gTapX = xCoord(car(inst~>bBox)) - 0.65
          dbCreatePath(layCv list("Poly" "drawing") list(list(gTapX yGate) list(gMaxX+0.1 yGate)) 0.16)
          myM1Pad(layCv gTapX yGate)
          dbCreateVia(layCv vdM1PO list(gTapX yGate) "R0")
          dbCreateVia(layCv vdM2M1 list(gTapX yGate) "R0")
          myDropM2ToM3(layCv vdM3M2 netTracks netPts gNet gTapX yGate)
        )
      )
    )
  )

  ; ---- Route |Rz (resnsnpoly) ----
  foreach(inst layCv~>instances
    when(inst~>name == "|Rz"
      foreach(it inst~>instTerms
        when(it~>net && (it~>name == "PLUS" || it~>name == "MINUS")
          let((fig pt netName)
            fig = car(car(it~>term~>pins)~>figs)
            pt = dbTransformPoint(myBBoxCenter(fig~>bBox) inst~>transform)
            netName = it~>net~>name
            myM1Pad(layCv xCoord(pt) yCoord(pt))
            dbCreateVia(layCv vdM2M1 pt "R0")
            myDropM2ToM3(layCv vdM3M2 netTracks netPts netName xCoord(pt) yCoord(pt))
          )
        )
      )
    )
  )

  ; ---- Route |Cc (mimcap) at bottom (x = 56.1..88.3, y = -52.3..-20.1) ----
  foreach(inst layCv~>instances
    when(inst~>name == "|Cc"
      foreach(it inst~>instTerms
        when(it~>net
          let((fig bb netName ty x y)
            fig = car(car(it~>term~>pins)~>figs)
            bb = dbTransformBBox(fig~>bBox inst~>transform)
            netName = it~>net~>name
            ty = netTracks[netName]
            if(it~>name == "PLUS" then
              x = xCoord(car(bb)) + 1.0
              y = yCoord(cadr(bb)) - 0.5
              printf("CC_PLUS net=%s x=%.3f y=%.3f -> ty=%.3f\n" netName x y ty)
              dbCreatePath(layCv list("Metal3" "drawing") list(list(x y) list(x ty)) 0.3)
              netPts[netName] = cons(x netPts[netName])
            else
              x = xCoord(cadr(bb)) - 1.0
              y = yCoord(cadr(bb)) - 0.2
              myDropM2ToM3(layCv vdM3M2 netTracks netPts netName x y)
            )
          )
        )
      )
    )
  )

  ; ---- Shared Nwell for PMOS row + Nwell taps connected to VDD ----
  ; Carefully placed X positions: 0.0 (left of M8 gTap=0.93), 12.2 (between M5 and M1), 22.0 (between M1 and M2), 31.2 (between M2 and M7), 43.0 (right of M7)
  dbCreateRect(layCv list("Nwell" "drawing") list(list(-0.5 -0.8) list(44.0 4.0)))
  foreach(tx list(0.0 12.2 22.0 31.2 43.0)
    dbCreateVia(layCv vdNwell list(tx 3.35) "R0")
    myM1Pad(layCv tx 3.35)
    dbCreateVia(layCv vdM2M1 list(tx 3.35) "R0")
    myDropM2ToM3(layCv vdM3M2 netTracks netPts "VDD" tx 3.35)
  )

  ; ---- Psub taps below NMOS row connected to VSS ----
  ; X positions clear of all M2 drops: 12.2, 22.0, 31.2, 43.0
  foreach(tx list(12.2 22.0 31.2 43.0)
    dbCreateVia(layCv vdPsub list(tx -12.6) "R0")
    myM1Pad(layCv tx -12.6)
    dbCreateVia(layCv vdM2M1 list(tx -12.6) "R0")
    myDropM2ToM3(layCv vdM3M2 netTracks netPts "VSS" tx -12.6)
  )

  ; ---- Connect horizontal Metal3 trunks for every net ----
  foreach(netName netPts
    let((xs minX maxX ty)
      xs = netPts[netName]
      ty = netTracks[netName]
      when(xs && ty
        minX = apply('min xs)
        maxX = apply('max xs)
        when(maxX > minX
          dbCreatePath(layCv list("Metal3" "drawing") list(list(minX ty) list(maxX ty)) 0.3)
        )
      )
    )
  )

  ; ---- Place Metal3 I/O pins + labels cleanly at x = -1.5 ----
  foreach(term layCv~>terminals
    let((netName ty px rect minX)
      netName = term~>name
      ty = netTracks[netName]
      px = -1.5
      foreach(pin term~>pins
        foreach(fig pin~>figs
          dbDeleteObject(fig)
        )
      )
      when(ty && netPts[netName]
        minX = apply('min netPts[netName])
        when(minX > px
          dbCreatePath(layCv list("Metal3" "drawing") list(list(px ty) list(minX ty)) 0.3)
        )
        dbCreateRect(layCv list("Metal3" "drawing") list(list(px-0.25 ty-0.25) list(px+0.25 ty+0.25)))
        rect = dbCreateRect(layCv list("Metal3" "pin") list(list(px-0.25 ty-0.25) list(px+0.25 ty+0.25)))
        dbCreatePin(term~>net rect nil car(term~>pins))
        dbCreateLabel(layCv list("Metal3" "label") list(px ty) netName "centerCenter" "R0" "stick" 0.25)
      )
    )
  )

  dbSave(layCv)
  dbClose(layCv)
  dbClose(schCv)
  printf("LAYOUT_CLEAN_V5_DONE\n")
)
exit()
