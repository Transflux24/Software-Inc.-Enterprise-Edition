using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Reflection;
using UnityEngine;

namespace EnterpriseEdition.Testing
{
    public sealed partial class SoftwarePilotProbe
    {
        private const string VideoEditorType = "Video Editor";
        private const string VideoCategory = "Video Editing";
        private const string TimelineMarkers = "Timecode markers";
        private static readonly string[] AssemblyVideoOptions = { "Shot bins", "Ripple edits", "Edit decision list export", TimelineMarkers };
        private static readonly (string Name, string Spec, string ToolType, string[] Options)[] VideoLicenseGroups =
        {
            ("Titles and overlays", "2D", EditorType, new[] { "Title cards", "Layered overlays" }),
            ("Soundtrack editing", "Audio", AudioToolType, new[] { "Audio fades" }),
            ("3D compositing", "3D", Editor3DType, new[] { "3D layer transforms", "Animated scene tracks" })
        };
        private static readonly (string Name, int[] Groups)[] VideoProjects =
        {
            ("Pilot Assembly Video Editor", new int[0]),
            ("Pilot Finishing Video Editor", new[] { 0, 1 }),
            ("Pilot Titles Video Editor", new[] { 0 }),
            ("Pilot Soundtrack Video Editor", new[] { 1 }),
            ("Pilot Compositing Video Editor", new[] { 2 }),
            ("Pilot Finishing Video Editor with 3D", new[] { 0, 1, 2 })
        };
        private static readonly FieldInfo VideoToolRecords = typeof(SoftwareProduct).GetField("_tools", BindingFlags.Instance | BindingFlags.NonPublic);

        // Observe the loaded IDs before the cap repair uses the resolved licenses.
        public static void TraceVideoToolsBeforeRepair(MarketSimulation market)
        {
            foreach (var product in market.GetAllProducts(archived: false).Where(product =>
                product.Type.Name == VideoEditorType && product.DevCompany is SimulatedCompany))
            {
                product.InitTools();
                var records = (Dictionary<uint, float>)VideoToolRecords.GetValue(product);
                var suppliers = records.Keys.Select(id => (Id: id,
                    Product: market.GetProduct(id, withMock: true))).ToArray();
                var missing = VideoLicenseGroups.Where(group => product.Features.Any(feature => feature.Name == group.Name) &&
                    !suppliers.Any(supplier => supplier.Product?.Type.Name == group.ToolType)).Select(group => group.ToolType).ToArray();
                if (missing.Length == 0) continue;
                Debug.Log(Prefix + $"VIDEO EDITOR preRepair id={product.ID} start={product.DevStart} release={product.Release} " +
                    $"missing={string.Join(",", missing)} records=" +
                    string.Join(",", suppliers.Select(supplier => $"{supplier.Id}:{supplier.Product?.Type.Name ?? "unresolved"}")));
            }
        }

        private static void VerifyVideoEditorBuilds(MarketSimulation market, bool reload)
        {
            var video = market.SoftwareTypes[VideoEditorType];
            var category = video.Categories[VideoCategory];
            var timeline = (SpecFeature)video.Features["Timeline editing"];
            Require(video.Categories.Count == 1 && video.SupportsOS("Computer") && !video.SupportsOS("Console") &&
                video.InHouse && !video.IsUnlocked(89) && video.IsUnlocked(90),
                "the Video Editor has one Computer OS market that opens in 1990");
            Require(timeline.Spec == "System" && timeline.IsForced(category.Name) && timeline.Dependencies.Length == 0,
                "every video build gets a timeline core without a tool license");
            foreach (var group in VideoLicenseGroups)
            {
                var feature = (SpecFeature)video.Features[group.Name];
                Require(feature.Spec == group.Spec && !feature.IsForced(category.Name) && feature.Dependencies.SequenceEqual(new[] { group.ToolType }),
                    group.Name + " independently licenses " + group.ToolType);
            }

            var now = SDateTime.Now();
            if (!video.IsUnlocked(now.Year))
            {
                Require(market.GetAllProducts(archived: true).All(product => product.Type != video), "no Video Editor ships ahead of its unlock");
                Debug.Log(Prefix + "VIDEO EDITOR locked=true");
                return;
            }

            var company = GameSettings.Instance.MyCompany;
            string[] names = VideoProjects.Select(project => project.Name).ToArray();
            var available = VideoLicenseGroups.Select(group => market.GetLatestTech(group.Spec, now, category, company)).ToArray();
            bool atUnlock = now.RealYear == 1990;
            if (!reload)
            {
                var marketProducts = market.GetAllProducts(archived: false).ToArray();
                var systems = marketProducts.Where(product => product.Type.Name == "Operating System" &&
                    product.Category.Name == "Computer" && !product.InHouse).OrderByDescending(product => product.Userbase).ToArray();
                var basicOS = systems.FirstOrDefault(os => !os.TechLevels.ContainsKey("3D"));
                var capableOS = systems.FirstOrDefault(Is3DComputerOS);
                Debug.Log(Prefix + $"VIDEO EDITOR market year={now.RealYear} computerOS={systems.Length} " +
                    $"with3D={systems.Count(Is3DComputerOS)} without3D={systems.Count(os => !os.TechLevels.ContainsKey("3D"))}");
                LogRivalVideoMarket(market, video, "start");
                Require(capableOS != null, "the market offers a public 3D-capable Computer OS");
                if (atUnlock) Require(basicOS != null, "the 1990 market offers a public Computer OS without 3D");
                var assemblyOS = basicOS ?? capableOS;

                var tools = VideoLicenseGroups.Select((group, index) =>
                {
                    var supplier = marketProducts.Where(product => product.Type.Name == group.ToolType &&
                        !product.InHouse && !product.DevCompany.Player && product.TechLevels.TryGetValue(group.Spec, out var tech) &&
                        tech.Year < available[index].Year && product.Features.OfType<SpecFeature>().Any(feature => feature.Spec == group.Spec))
                        .OrderByDescending(product => product.TechLevels[group.Spec].Year).ThenByDescending(product => product.Release.ToInt()).FirstOrDefault();
                    Require(supplier != null, $"the {now.RealYear} market offers a rival {group.ToolType} below the available {group.Spec} tech ({available[index].Year})");
                    return supplier;
                }).ToArray();

                var designs = VideoProjects.Select(project => QueueVideoDesign(project.Name, project.Groups,
                    project.Groups.Contains(2) ? capableOS : assemblyOS, tools, available,
                    project.Groups.Length == VideoLicenseGroups.Length ? basicOS : null)).ToArray();
                Debug.Log(Prefix + string.Format(CultureInfo.InvariantCulture,
                    "VIDEO EDITOR effort assembly={0:F2} finishing={1:F2} finishing3D={2:F2} basicOS={3} capableOS={4}",
                    designs[0].DevTime, designs[1].DevTime, designs[5].DevTime, assemblyOS.ID, capableOS.ID));
                DevelopAndSell(market, designs, names, physicalCopies: 100000);
            }
            LogRivalVideoMarket(market, video, reload ? "reload" : "save");

            var products = names.Select(name => company.Products.Single(product => product.Name == name)).ToArray();
            var basicTarget = products[0].GetOSs().Single();
            var capableTarget = products[4].GetOSs().Single();
            Require(!atUnlock || !basicTarget.TechLevels.ContainsKey("3D"), "Assembly retains its non-3D Computer OS in 1990");
            Require(Is3DComputerOS(capableTarget), "compositing retains a 3D-capable Computer OS");
            var soloReleases = VideoLicenseGroups.Select((group, index) =>
                products[VideoProjects.ToList().FindIndex(project => project.Groups.Length == 1 && project.Groups[0] == index)]).ToArray();
            for (int index = 0; index < VideoProjects.Length; index++)
            {
                var project = VideoProjects[index];
                var product = products[index];
                var groups = project.Groups.Select(group => VideoLicenseGroups[group]).ToArray();
                Require(product.Type == video && product.Category == category && product.Features.Contains(timeline) &&
                    product.GetOSs().SequenceEqual(new[] { project.Groups.Contains(2) ? capableTarget : basicTarget }) &&
                    product.Features.OfType<SubFeature>().Select(feature => feature.Name).ToHashSet().SetEquals(VideoOptions(project.Groups)),
                    product.Name + " retains the timeline, feature options, and its target OS");
                Require(product.TechLevels.Keys.ToHashSet().SetEquals(groups.Select(group => group.Spec).Append("System")) &&
                    product.GetTools().Select(tool => tool.Item1.Type.Name).ToHashSet().SetEquals(groups.Select(group => group.ToolType)) &&
                    product.GetTools().Count() == project.Groups.Length, product.Name + " retains exactly the selected specializations and licenses");
                foreach (int groupIndex in project.Groups)
                {
                    var group = VideoLicenseGroups[groupIndex];
                    var solo = soloReleases[groupIndex];
                    var tool = solo.GetTools().Single().Item1;
                    Require(!tool.DevCompany.Player && product.TechLevels[group.Spec].Year == solo.TechLevels[group.Spec].Year &&
                        product.TechLevels[group.Spec].Year < available[groupIndex].Year,
                        product.Name + " retains the cap observed in the independently licensed " + group.Name + " release");
                    RequireCreativeLicense(product, tool, group.Spec);
                }
            }

            Require(products[0].Submarkets[0] == products[0].Submarkets.Max() && products[1].Submarkets[1] == products[1].Submarkets.Max(),
                "Assembly targets Editing and Finishing targets Finishing");
            Debug.Log(Prefix + "TOOL " + products[0].Name + " osId=" + basicTarget.ID + " licenses=0 3D=false " +
                "osHas3D=" + basicTarget.TechLevels.ContainsKey("3D"));
            LogPaidSales(names);
        }

        private static string[] VideoOptions(int[] groups)
        {
            return groups.Length == 0 ? AssemblyVideoOptions : groups.SelectMany(index => VideoLicenseGroups[index].Options)
                .Append(TimelineMarkers).ToArray();
        }

        private static void LogRivalVideoMarket(MarketSimulation market, SoftwareType video, string phase)
        {
            var rivals = market.GetAllProducts(archived: true).Where(product => product.Type == video &&
                !product.DevCompany.Player && !product.InHouse).OrderBy(product => product.Release.ToInt()).ToArray();
            var compositors = rivals.Where(product => product.TechLevels.ContainsKey("3D")).ToArray();
            int unresolvedPlatforms = 0;
            int incompatibleCompositors = 0;
            foreach (var product in compositors)
            {
                var platforms = product.GetOSs().ToArray();
                if (platforms.Length > 0 && platforms.All(Is3DComputerOS)) continue;
                if (platforms.Length == 0) unresolvedPlatforms++;
                else incompatibleCompositors++;
                Debug.Log(Prefix + $"VIDEO EDITOR rivalPlatformMismatch phase={phase} id={product.ID} archived={product.Archived} " +
                    "targets=" + string.Join(",", platforms.Select(os => $"{os.ID}:{Is3DComputerOS(os)}")));
            }
            int unresolvedLicenses = 0;
            int overCap = 0;
            foreach (var product in rivals)
            {
                foreach (var group in VideoLicenseGroups.Where(group => product.Features.Contains(video.Features[group.Name])))
                {
                    var tool = product.GetTools().Select(license => license.Item1).FirstOrDefault(candidate => candidate.Type.Name == group.ToolType);
                    product.TechLevels.TryGetValue(group.Spec, out var tech);
                    TechLevel cap = null;
                    tool?.TechLevels.TryGetValue(group.Spec, out cap);
                    if (cap == null) unresolvedLicenses++;
                    else if (tech != null && tech.Year > cap.Year) overCap++;
                    else continue;
                    Debug.Log(Prefix + $"VIDEO EDITOR rivalLicenseMismatch phase={phase} id={product.ID} archived={product.Archived} spec={group.Spec} toolId={tool?.ID} " +
                        $"productTech={tech?.ActualYear} toolTech={cap?.ActualYear}");
                }
            }
            Debug.Log(Prefix + $"VIDEO EDITOR rivals phase={phase} publicReleases={rivals.Length} firstRelease={rivals.FirstOrDefault()?.Release} " +
                $"compositors={compositors.Length} incompatibleCompositors={incompatibleCompositors} " +
                $"unresolvedPlatforms={unresolvedPlatforms} unresolvedLicenses={unresolvedLicenses} overCap={overCap}");
            Require(overCap == 0, "rival Video Editors stay within their recorded tool caps during " + phase);
        }

        private static void VerifyRivalVideoUpdates(MarketSimulation market, bool reload)
        {
            var video = market.SoftwareTypes[VideoEditorType];
            var activeRivals = market.GetAllProducts(archived: false).Where(product => product.Type == video &&
                product.DevCompany is SimulatedCompany).OrderBy(product => product.ID).ToArray();
            var now = SDateTime.Now();
            foreach (var group in VideoLicenseGroups)
            {
                var levels = market.TechLevels[group.Spec];
                var oldest = levels.First();
                var latest = levels.Last();
                var candidates = activeRivals.Where(product => product.Features.Contains(video.Features[group.Name]) &&
                    product.TechLevels.ContainsKey(group.Spec)).Select(product => (Product: product, Tool: product.GetTools()
                        .Select(record => record.Item1).FirstOrDefault(tool => tool.Type.Name == group.ToolType))).ToArray();
                var licensed = candidates.FirstOrDefault(candidate => candidate.Tool != null &&
                    candidate.Tool.TechLevels.TryGetValue(group.Spec, out var limit) &&
                    levels.Any(tech => oldest.Year < tech.Year && tech.Year < limit.Year) && limit.Year < latest.Year);
                Require(licensed.Product != null, "the replay has a rival with a usable " + group.Spec + " license cap");
                var rival = licensed.Product;
                var cap = licensed.Tool.TechLevels[group.Spec];
                if (!reload)
                {
                    var withinCap = levels.Last(tech => tech.Year < cap.Year);
                    var valid = new Dictionary<string, TechLevel> { [group.Spec] = withinCap };
                    var proposal = new Dictionary<string, TechLevel> { [group.Spec] = latest };
                    var otherTech = rival.TechLevels.Where(tech => tech.Key != group.Spec).ToArray();
                    int bugs = rival.Bugss;
                    rival.TechLevels[group.Spec] = oldest;
                    rival.Update(0, 0, valid, now);
                    Require(rival.TechLevels[group.Spec] == withinCap, "a valid " + group.Spec + " upgrade is applied unchanged");
                    rival.Update(0, 1, proposal, now);
                    Require(rival.TechLevels[group.Spec] == cap && rival.Bugss == bugs + 1 && proposal[group.Spec] == latest &&
                        otherTech.All(tech => rival.TechLevels[tech.Key] == tech.Value),
                        "an above-cap " + group.Spec + " update clamps only its own tech and preserves the bug change and original proposal");
                    string version = rival.Version;
                    rival.Update(0, 0, proposal, now);
                    Require(rival.Version == version, "a repeated above-cap " + group.Spec + " proposal does not create an update");
                    Debug.Log(Prefix + $"VIDEO EDITOR update spec={group.Spec} valid={withinCap.ActualYear} requested={latest.ActualYear} applied={cap.ActualYear}");
                }
                Require(rival.TechLevels[group.Spec] == cap, "the updated rival is at its licensed " + group.Spec + " cap");
                Debug.Log(Prefix + $"TOOL Rival Video Editor spec={group.Spec} id={rival.ID} toolId={licensed.Tool.ID} tech={cap.ActualYear}");

                foreach (var unresolved in candidates.Where(candidate => candidate.Tool == null))
                {
                    var product = unresolved.Product;
                    var current = product.TechLevels[group.Spec];
                    if (!reload)
                    {
                        int bugs = product.Bugss;
                        product.Update(0, 1, new Dictionary<string, TechLevel> { [group.Spec] = latest }, now);
                        Require(product.TechLevels[group.Spec] == current && product.Bugss == bugs + 1,
                            "an unresolved " + group.Spec + " license blocks the tech change while the bug change still applies");
                    }
                    Debug.Log(Prefix + $"TOOL Rival Video Editor unresolved spec={group.Spec} id={product.ID} tech={current.ActualYear}");
                }
            }
            if (reload && now.RealYear == 2010) VerifyRivalReleaseLicenseRecords((SimulatedCompany)activeRivals[0].DevCompany, now);
        }

        private static void VerifyRivalReleaseLicenseRecords(SimulatedCompany rival, SDateTime now)
        {
            var template = GameSettings.Instance.MyCompany.Products.Single(product => product.Name == VideoProjects[5].Name);
            var tools = template.GetTools().ToDictionary(record => record.Item1.Type.Name, record => record.Item1);
            var project = new SimulatedCompany.ProductPrototype("Pilot zero-fee licenses", template.Type, template.Category,
                tools, template.GetOSs().ToArray(), 1, 1, 0.8, 0.8, template.Price, false, template.Submarkets.ToArray(),
                rival, false, 0.2f, null, template.Features.ToArray(), new Dictionary<string, TechLevel>(template.TechLevels), 0, null, null)
            {
                DevStart = now - new SDateTime(0, 1, 0),
                ReleaseDate = now
            };
            const float recordedFee = 175f;
            project.Tools.Add(tools[EditorType], recordedFee);
            var released = project.ToProduct(now, null);
            Require(released.GetTools().Count() == tools.Count && tools.Values.All(released.HasTool) &&
                released.GetToolValue(tools[EditorType]) == recordedFee &&
                released.GetToolValue(tools[AudioToolType]) == 0 && released.GetToolValue(tools[Editor3DType]) == 0,
                "the native release retains both zero-fee choices and the existing paid license record");
            Debug.Log(Prefix + "VIDEO EDITOR releaseRecords paidPreserved=1 zeroFeePreserved=2");
        }

        private static DesignDocument QueueVideoDesign(string name, int[] groups, SoftwareProduct platform, SoftwareProduct[] tools,
            TechLevel[] available, SoftwareProduct incompatiblePlatform)
        {
            var design = HUD.Instance.docWindow;
            design.ShowWith(VideoEditorType, VideoCategory);
            if (design.CurrentPage == 0) design.ChangePage(1);
            SelectExactPilotPlatform(design, name, platform);
            if (!platform.TechLevels.ContainsKey("3D"))
            {
                var compositing = design.FeatureCards.Single(card => card.Feature.Spec == "3D");
                Require(!compositing.MainToggle.interactable && !compositing.MainToggle.isOn,
                    name + " cannot enable 3D compositing on a Computer OS without 3D");
            }

            var options = VideoOptions(groups);
            SelectOnlyFeatures(design, options);
            if (incompatiblePlatform != null)
            {
                var compositing = design.FeatureCards.Single(card => card.Feature.Spec == "3D");
                PickCreativeTool(design, name, tools[2]);
                SelectExactPilotPlatform(design, name, incompatiblePlatform);
                Require(!compositing.MainToggle.interactable && !compositing.MainToggle.isOn && !design.GetNeeds().ContainsKey(Editor3DType),
                    "switching to a non-3D Computer OS clears compositing and its active 3D Editor license");
                SelectExactPilotPlatform(design, name, platform);
                Require(compositing.MainToggle.interactable && !compositing.MainToggle.isOn && !design.GetNeeds().ContainsKey(Editor3DType),
                    "switching back enables the compositing choice without silently reactivating its license");
                SelectOnlyFeatures(design, options);
                Debug.Log(Prefix + "VIDEO EDITOR platformSwitch clearsCompositing=true clearsLicense=true canReselect=true");
            }
            foreach (int index in groups)
            {
                PickCreativeTool(design, name, tools[index]);
                ExerciseCreativeTechnologyCap(design, name, tools[index], VideoLicenseGroups[index].Spec, available[index]);
            }
            Require(design.GetNeeds().Keys.ToHashSet().SetEquals(groups.Select(index => VideoLicenseGroups[index].ToolType)),
                name + " requires only the tools for its selected options");
            var queued = QueuePreparedCreativeDesign(design, name, options);
            foreach (int index in groups)
            {
                string spec = VideoLicenseGroups[index].Spec;
                Require(queued.TechLevels[spec] == tools[index].TechLevels[spec], name + " queued at its licensed " + spec + " cap");
            }
            return queued;
        }

    }
}
