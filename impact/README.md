# Impact and deployment

Project Redline began as a computer-vision study and became a road-safety intervention in
Kanpur, Uttar Pradesh. This section records what was done on the road, what evidence for it
exists, and how it relates to the model. Claims are graded:

* **Documented**: supported by a photograph or record in the project files.
* **Stated**: asserted consistently by the project author; no primary record located.
* **Unverified**: no supporting record located; not to be repeated as fact.

## Timeline

| When | What | Grade |
|---|---|---|
| Jul 2025 | Working paper on reflector detection with YOLOv8 drafted and peer-commented | Documented (Google Doc history) |
| Aug to Nov 2025 | Reflector-fitting drives on informal vehicles with Kanpur Traffic Police | Documented (photographs) |
| Nov 2025 | Recognition by the Kanpur Traffic Police during Yatayat Maah (road-safety month) | Partly documented (standee photograph; no certificate in files) |
| 2026 | Louver-Optic passive reflector designed (paper design; not prototyped) | Documented as a design |

## The intervention

| Claim | Grade | Evidence and notes |
|---|---|---|
| Collaboration with Kanpur Traffic Police | **Documented** | Photographs of officers fitting reflectors and engaging drivers (below). |
| Engagement with more than 16 officers | **Stated** | Consistent across documents; a recommendation-letter draft says "about sixteen officers". No roster. Photographs show up to five officers in one frame. |
| Support from the Mayor of Kanpur | **Documented** (meeting) | Photograph of a project briefing in the Mayor's office. Letters exist but are private correspondence and are not reproduced. |
| Briefing with the DCP (Traffic) | **Documented** | Photograph in the traffic office. |
| 500+ recycled reflectors distributed | **Stated** | No distribution log, purchase record or per-vehicle list located. Individual installations are photographed. |
| Six corridors | **Stated** | Named in the evidence dossier: Bada Chauraha, GT Road, Kidwai Nagar, Barra, Swaroop Nagar, Panki industrial area. No per-corridor counts. |
| In-principle agreement to check reflectors at annual inspections | **Stated** | No written agreement located. Keep the words "in principle". |
| "I commit to road visibility" pledge cards | **Documented** | Photographs of pledge cards with officers and drivers. |
| ~30% reduction in near-miss incidents | **Unverified** | See [NEAR_MISS_ANALYSIS.md](NEAR_MISS_ANALYSIS.md). No survey records, sample size, period or comparison group located. |

### Recommended wording

> Working with the Kanpur Traffic Police, the project ran reflector-fitting drives on informal
> vehicles at major Kanpur junctions in late 2025; the project reports more than 500 recycled
> reflectors fitted across six corridors. The project was recognised by the Traffic Police
> during road-safety month (November 2025).

Avoid: "reduced near misses by 30%", "saved lives", "the model identified the corridors".

## How the model relates to the deployment

Some later materials say the corridors were "identified using the YOLOv8 low-light visibility
dataset" or that the model was "trained on night traffic in Kanpur". The working paper does not
support this: the model was trained and evaluated on public datasets from Bengaluru (RVCE, via
Roboflow), West Bengal (IRUVD), worldwide web images (ExDark) and Germany (PVDN). No Kanpur
footage appears in any project file. The accurate description is:

1. The model study **motivated** the intervention by showing how hard unmarked rears are to
   detect in low light, and by sampling reflector absence by vehicle type in public data.
2. Corridors were **chosen with the Traffic Police**, based on their knowledge of busy and
   accident-prone junctions.
3. The model was **not** used to select vehicles or corridors in Kanpur.

The repository makes a concrete future link possible: the detector in this repository can
count unmarked rears in night footage from fixed cameras, which is the objective outcome
measure proposed in the follow-up study design in [NEAR_MISS_ANALYSIS.md](NEAR_MISS_ANALYSIS.md).

## The improved reflector (Louver-Optic)

Field work showed that flat reflective tape collects dust and water and loses brightness. The
author designed a passive, injection-moulded rear reflector with downward-overhanging louvered
facets intended to shed dirt and to angle returned light towards following drivers at different
eye heights. **It has not been prototyped or tested.** Design details are withheld from this
repository while a patent filing is considered.

## Photographs

Photographs are © the project author, all rights reserved (not covered by the repository's
open licences). They show public road-safety activity with uniformed officers. A business
telephone number visible in one image has been blurred. People shown should be asked before
these images are used outside this repository.

| | |
|---|---|
| ![Officer and student fitting a reflector to an e-rickshaw](photos/erickshaw_officer_install.jpg) | ![Officer and student speaking with a goods-carrier driver](photos/goods_carrier_driver_talk.jpg) |
| Fitting a reflector to an e-rickshaw with a traffic officer | Speaking with a goods-carrier driver (phone number blurred) |
| ![Project team with Kanpur Traffic Police](photos/police_team.jpg) | ![Briefing in the Mayor's office](photos/mayor_briefing.jpg) |
| With Kanpur Traffic Police officers | Briefing at the Mayor's office |
| ![Traffic office briefing](photos/dcp_traffic_office.jpg) | ![Road-safety month standee](photos/traffic_month_standee.jpg) |
| Briefing at the DCP (Traffic) office | Yatayat Maah (road-safety month) standee |
| ![Pledge cards with officer](photos/pledge_cards_officer.jpg) | ![Driver pledge conversation](photos/driver_pledge_conversation.jpg) |
| "I commit to road visibility" pledge cards | Pledge conversation with a driver |
| ![Rickshaw driver installation](photos/rickshaw_driver_install.jpg) | ![Auto-rickshaw pledge](photos/auto_officer_pledge.jpg) |
| Fitting a reflector with a rickshaw driver | Auto-rickshaw driver and officer |

## Media

The project's evidence report lists posts by the official Kanpur Traffic Police and Kanpur Nagar
Police social-media accounts. Links were not opened or archived during this audit; they should be
archived (e.g. with the Internet Archive) and added here by the author.
