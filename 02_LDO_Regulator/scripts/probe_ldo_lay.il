; Probe layout bboxes of lxGenFromSource instances for OpAmp_90nm/ldo_90nm
let((schCv layCv oldObj)
  oldObj = ddGetObj("OpAmp_90nm" "ldo_90nm" "layout")
  when(oldObj ddDeleteObj(oldObj))
  schCv = dbOpenCellViewByType("OpAmp_90nm" "ldo_90nm" "schematic" "schematic" "r")
  layCv = lxGenFromSource(schCv ?layLibName "OpAmp_90nm" ?layCellName "ldo_90nm" ?layViewName "layout" ?initCreatePins t ?initCreateInstances t ?initCreateBoundary t)
  foreach(inst layCv~>instances
    printf("LAY_INST %s (%s/%s) xy=%L orient=%s bBox=%L\n" inst~>name inst~>libName inst~>cellName inst~>xy inst~>orient inst~>bBox)
    when(inst~>name == "|R1" || inst~>name == "|MPASS" || inst~>name == "|I_EA"
      foreach(it inst~>instTerms
        when(it~>net
          foreach(pn it~>term~>pins
            foreach(fg pn~>figs
              printf("  TERM %s (net=%s) lpp=%L bBox=%L\n" it~>name it~>net~>name fg~>lpp dbTransformBBox(fg~>bBox inst~>transform))
            )
          )
        )
      )
    )
  )
  dbSave(layCv)
  dbClose(layCv)
  dbClose(schCv)
)
exit()
