# Road-safety work in Kanpur

Project Redline started as a computer-vision study and turned into road-safety work on the
ground in Kanpur, Uttar Pradesh.

## Timeline

| When | What |
|---|---|
| Jul 2025 | Working paper on rear-reflector detection with YOLOv8 |
| Aug to Nov 2025 | Reflector-fitting drives on informal vehicles with the Kanpur Traffic Police |
| Nov 2025 | Recognition by the Kanpur Traffic Police during Yatayat Maah (road-safety month) |
| 2026 | Louver-Optic passive reflector designed |

## What we did

* Worked with the Kanpur Traffic Police and more than 16 officers on reflector-fitting drives.
* Fitted more than 500 recycled reflectors to rickshaws, e-rickshaws and goods carriers across
  six corridors: Bada Chauraha, GT Road, Kidwai Nagar, Barra, Swaroop Nagar and the Panki
  industrial area.
* Talked to drivers about being seen at night and ran an "I commit to road visibility" pledge.
* Briefed the Office of the Mayor of Kanpur and the DCP (Traffic).
* Reached an in-principle agreement for reflectors to be checked at annual vehicle inspections.

## How the model relates to this work

The 2025 study showed how hard unmarked rears are to see in low-light images, and that motivated
the fitting drives. The corridors were chosen with the Traffic Police, based on their knowledge of
busy and accident-prone junctions. The model was trained on public datasets, not on Kanpur
footage, and it was not used to pick vehicles or corridors.

The next step is to turn the detector into a measuring tool: count rears with no visible red cue
in fixed-camera night footage on these corridors, before and after fitting. A study design for
that is in [STUDY_DESIGN.md](STUDY_DESIGN.md).

## The improved reflector (Louver-Optic)

Flat reflective tape collects dust and water and loses brightness. The Louver-Optic is a passive,
injection-moulded rear reflector with downward-overhanging louvered facets, meant to shed dirt and
to angle returned light towards following drivers at different eye heights. It is at the design
stage. Design details are not included here while a patent filing is considered.

## Photographs

Photographs are © the project author, all rights reserved (not covered by the repository's open
licences). A business telephone number visible in one image has been blurred.

| | |
|---|---|
| ![Officer and student fitting a reflector to an e-rickshaw](photos/erickshaw_officer_install.jpg) | ![Officer and student speaking with a goods-carrier driver](photos/goods_carrier_driver_talk.jpg) |
| Fitting a reflector to an e-rickshaw with a traffic officer | Speaking with a goods-carrier driver |
| ![Project team with Kanpur Traffic Police](photos/police_team.jpg) | ![Briefing in the Mayor's office](photos/mayor_briefing.jpg) |
| With Kanpur Traffic Police officers | Briefing at the Mayor's office |
| ![Traffic office briefing](photos/dcp_traffic_office.jpg) | ![Road-safety month standee](photos/traffic_month_standee.jpg) |
| Briefing at the DCP (Traffic) office | Yatayat Maah (road-safety month) standee |
| ![Pledge cards with officer](photos/pledge_cards_officer.jpg) | ![Driver pledge conversation](photos/driver_pledge_conversation.jpg) |
| "I commit to road visibility" pledge cards | Pledge conversation with a driver |
| ![Rickshaw driver installation](photos/rickshaw_driver_install.jpg) | ![Auto-rickshaw pledge](photos/auto_officer_pledge.jpg) |
| Fitting a reflector with a rickshaw driver | Auto-rickshaw driver and officer |
