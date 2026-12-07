\ Model cvrp
\ LP format - for model browsing. Use MPS format to capture full model detail.
Minimize
  0 arcs[0,0] + 50.64 arcs[0,1] + 34.58 arcs[0,2] + 36.09 arcs[0,3]
   + 42.03 arcs[0,4] + 38.81 arcs[0,5] + 35.64 arcs[1,0] + 85.55 arcs[1,2]
   + 83.11 arcs[1,3] + 59.15 arcs[1,4] + 54.67 arcs[1,5] + 38.04 arcs[2,0]
   + 79.77 arcs[2,1] + 4.75 arcs[2,3] + 74.36 arcs[2,4] + 23.05 arcs[2,5]
   + 32.81 arcs[3,0] + 62.93 arcs[3,1] + 4.06 arcs[3,2] + 58.36 arcs[3,4]
   + 19.39 arcs[3,5] + 38.58 arcs[4,0] + 64.75 arcs[4,1] + 60.52 arcs[4,2]
   + 60.84 arcs[4,3] + 88.74 arcs[4,5] + 43.91 arcs[5,0] + 82.22 arcs[5,1]
   + 20.48 arcs[5,2] + 13.93 arcs[5,3] + 69.12 arcs[5,4]
Subject To
 enter_once[0]: arcs[0,1] + arcs[1,1] + arcs[2,1] + arcs[3,1] + arcs[4,1]
   + arcs[5,1] = 1
 enter_once[1]: arcs[0,2] + arcs[1,2] + arcs[2,2] + arcs[3,2] + arcs[4,2]
   + arcs[5,2] = 1
 enter_once[2]: arcs[0,3] + arcs[1,3] + arcs[2,3] + arcs[3,3] + arcs[4,3]
   + arcs[5,3] = 1
 enter_once[3]: arcs[0,4] + arcs[1,4] + arcs[2,4] + arcs[3,4] + arcs[4,4]
   + arcs[5,4] = 1
 enter_once[4]: arcs[0,5] + arcs[1,5] + arcs[2,5] + arcs[3,5] + arcs[4,5]
   + arcs[5,5] = 1
 leave_once[0]: arcs[1,0] + arcs[1,1] + arcs[1,2] + arcs[1,3] + arcs[1,4]
   + arcs[1,5] = 1
 leave_once[1]: arcs[2,0] + arcs[2,1] + arcs[2,2] + arcs[2,3] + arcs[2,4]
   + arcs[2,5] = 1
 leave_once[2]: arcs[3,0] + arcs[3,1] + arcs[3,2] + arcs[3,3] + arcs[3,4]
   + arcs[3,5] = 1
 leave_once[3]: arcs[4,0] + arcs[4,1] + arcs[4,2] + arcs[4,3] + arcs[4,4]
   + arcs[4,5] = 1
 leave_once[4]: arcs[5,0] + arcs[5,1] + arcs[5,2] + arcs[5,3] + arcs[5,4]
   + arcs[5,5] = 1
 flow_cons: arcs[0,1] + arcs[0,2] + arcs[0,3] + arcs[0,4] + arcs[0,5]
   - arcs[1,0] - arcs[2,0] - arcs[3,0] - arcs[4,0] - arcs[5,0] = 0
 rounded_cap[0]: arcs[1,0] + arcs[1,2] + arcs[1,3] + arcs[1,4] + arcs[1,5]
   >= 1
 rounded_cap[1]: arcs[2,0] + arcs[2,1] + arcs[2,3] + arcs[2,4] + arcs[2,5]
   >= 1
 rounded_cap[2]: arcs[3,0] + arcs[3,1] + arcs[3,2] + arcs[3,4] + arcs[3,5]
   >= 1
 rounded_cap[3]: arcs[4,0] + arcs[4,1] + arcs[4,2] + arcs[4,3] + arcs[4,5]
   >= 1
 rounded_cap[4]: arcs[5,0] + arcs[5,1] + arcs[5,2] + arcs[5,3] + arcs[5,4]
   >= 1
 rounded_cap[5]: arcs[1,0] + arcs[1,3] + arcs[1,4] + arcs[1,5] + arcs[2,0]
   + arcs[2,3] + arcs[2,4] + arcs[2,5] >= 1
 rounded_cap[6]: arcs[1,0] + arcs[1,2] + arcs[1,4] + arcs[1,5] + arcs[3,0]
   + arcs[3,2] + arcs[3,4] + arcs[3,5] >= 1
 rounded_cap[7]: arcs[1,0] + arcs[1,2] + arcs[1,3] + arcs[1,5] + arcs[4,0]
   + arcs[4,2] + arcs[4,3] + arcs[4,5] >= 1
 rounded_cap[8]: arcs[1,0] + arcs[1,2] + arcs[1,3] + arcs[1,4] + arcs[5,0]
   + arcs[5,2] + arcs[5,3] + arcs[5,4] >= 1
 rounded_cap[9]: arcs[2,0] + arcs[2,1] + arcs[2,4] + arcs[2,5] + arcs[3,0]
   + arcs[3,1] + arcs[3,4] + arcs[3,5] >= 1
 rounded_cap[10]: arcs[2,0] + arcs[2,1] + arcs[2,3] + arcs[2,5] + arcs[4,0]
   + arcs[4,1] + arcs[4,3] + arcs[4,5] >= 1
 rounded_cap[11]: arcs[2,0] + arcs[2,1] + arcs[2,3] + arcs[2,4] + arcs[5,0]
   + arcs[5,1] + arcs[5,3] + arcs[5,4] >= 1
 rounded_cap[12]: arcs[3,0] + arcs[3,1] + arcs[3,2] + arcs[3,5] + arcs[4,0]
   + arcs[4,1] + arcs[4,2] + arcs[4,5] >= 1
 rounded_cap[13]: arcs[3,0] + arcs[3,1] + arcs[3,2] + arcs[3,4] + arcs[5,0]
   + arcs[5,1] + arcs[5,2] + arcs[5,4] >= 1
 rounded_cap[14]: arcs[4,0] + arcs[4,1] + arcs[4,2] + arcs[4,3] + arcs[5,0]
   + arcs[5,1] + arcs[5,2] + arcs[5,3] >= 1
 rounded_cap[15]: arcs[1,0] + arcs[1,4] + arcs[1,5] + arcs[2,0] + arcs[2,4]
   + arcs[2,5] + arcs[3,0] + arcs[3,4] + arcs[3,5] >= 1
 rounded_cap[16]: arcs[1,0] + arcs[1,3] + arcs[1,5] + arcs[2,0] + arcs[2,3]
   + arcs[2,5] + arcs[4,0] + arcs[4,3] + arcs[4,5] >= 1
 rounded_cap[17]: arcs[1,0] + arcs[1,3] + arcs[1,4] + arcs[2,0] + arcs[2,3]
   + arcs[2,4] + arcs[5,0] + arcs[5,3] + arcs[5,4] >= 1
 rounded_cap[18]: arcs[1,0] + arcs[1,2] + arcs[1,5] + arcs[3,0] + arcs[3,2]
   + arcs[3,5] + arcs[4,0] + arcs[4,2] + arcs[4,5] >= 1
 rounded_cap[19]: arcs[1,0] + arcs[1,2] + arcs[1,4] + arcs[3,0] + arcs[3,2]
   + arcs[3,4] + arcs[5,0] + arcs[5,2] + arcs[5,4] >= 1
 rounded_cap[20]: arcs[1,0] + arcs[1,2] + arcs[1,3] + arcs[4,0] + arcs[4,2]
   + arcs[4,3] + arcs[5,0] + arcs[5,2] + arcs[5,3] >= 1
 rounded_cap[21]: arcs[2,0] + arcs[2,1] + arcs[2,5] + arcs[3,0] + arcs[3,1]
   + arcs[3,5] + arcs[4,0] + arcs[4,1] + arcs[4,5] >= 1
 rounded_cap[22]: arcs[2,0] + arcs[2,1] + arcs[2,4] + arcs[3,0] + arcs[3,1]
   + arcs[3,4] + arcs[5,0] + arcs[5,1] + arcs[5,4] >= 1
 rounded_cap[23]: arcs[2,0] + arcs[2,1] + arcs[2,3] + arcs[4,0] + arcs[4,1]
   + arcs[4,3] + arcs[5,0] + arcs[5,1] + arcs[5,3] >= 1
 rounded_cap[24]: arcs[3,0] + arcs[3,1] + arcs[3,2] + arcs[4,0] + arcs[4,1]
   + arcs[4,2] + arcs[5,0] + arcs[5,1] + arcs[5,2] >= 1
 rounded_cap[25]: arcs[1,0] + arcs[1,5] + arcs[2,0] + arcs[2,5] + arcs[3,0]
   + arcs[3,5] + arcs[4,0] + arcs[4,5] >= 1
 rounded_cap[26]: arcs[1,0] + arcs[1,4] + arcs[2,0] + arcs[2,4] + arcs[3,0]
   + arcs[3,4] + arcs[5,0] + arcs[5,4] >= 1
 rounded_cap[27]: arcs[1,0] + arcs[1,3] + arcs[2,0] + arcs[2,3] + arcs[4,0]
   + arcs[4,3] + arcs[5,0] + arcs[5,3] >= 1
 rounded_cap[28]: arcs[1,0] + arcs[1,2] + arcs[3,0] + arcs[3,2] + arcs[4,0]
   + arcs[4,2] + arcs[5,0] + arcs[5,2] >= 1
 rounded_cap[29]: arcs[2,0] + arcs[2,1] + arcs[3,0] + arcs[3,1] + arcs[4,0]
   + arcs[4,1] + arcs[5,0] + arcs[5,1] >= 1
 rounded_cap[30]: arcs[1,0] + arcs[2,0] + arcs[3,0] + arcs[4,0] + arcs[5,0]
   >= 1
Bounds
\ Note: variable lower bounds are 0 unless specified otherwise
Binaries
 arcs[0,0] arcs[0,1] arcs[0,2] arcs[0,3] arcs[0,4] arcs[0,5] arcs[1,0]
 arcs[1,1] arcs[1,2] arcs[1,3] arcs[1,4] arcs[1,5] arcs[2,0] arcs[2,1]
 arcs[2,2] arcs[2,3] arcs[2,4] arcs[2,5] arcs[3,0] arcs[3,1] arcs[3,2]
 arcs[3,3] arcs[3,4] arcs[3,5] arcs[4,0] arcs[4,1] arcs[4,2] arcs[4,3]
 arcs[4,4] arcs[4,5] arcs[5,0] arcs[5,1] arcs[5,2] arcs[5,3] arcs[5,4]
 arcs[5,5]
End
