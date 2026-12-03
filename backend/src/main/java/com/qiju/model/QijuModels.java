package com.qiju.model;

import java.util.List;
import java.util.Map;

public final class QijuModels {
    private QijuModels() {}

    // --- 3D Scene JSON ---
    public record OpeningSpec(int wallIndex, double offset, double width, String type) {}

    public record PlacedItem(String uid, String code, double x, double z, double rotY) {}

    public record IslandSceneJson(
            List<List<Double>> walls,
            List<OpeningSpec> openings,
            String palette,
            String solarTerm,
            Double solarHour,
            List<PlacedItem> items
    ) {}

    // --- Auth ---
    public record LoginRequest(String username, String password) {}
    public record UserInfoDto(Long id, String username, String nickname, String role, String inviteCode, List<String> unlockedCodes) {}
    public record LoginResponse(String token, UserInfoDto user) {}

    // --- Module 1: Chronicle ---
    public record EraChronicleDto(
            Long id, String eraCode, String eraName, String periodSpan, int sortOrder,
            String archSummary, String interiorSummary, String postureMode,
            List<String> signatureFeatures, Map<String, Object> presetScene
    ) {}

    public record EraTectonicDto(
            String eraCode, String eraName, String periodSpan, int sortOrder,
            String modularSystem, String representativeMonument, String classicTreatise,
            double dougongHeightRatio, double eaveOverhangM, double roofPitchRatio,
            String roofCurveAlgorithm, List<Double> roofCurveWeights, double columnLeanPermille,
            int cornerRiseMm, int intercolumnarSets, String beamSystem, String postureLabel,
            double eyeHeightM, double windowSillM, String windowStyle, String tectonicSummary
    ) {}

    public record MonumentHotspotDto(
            String id, double x, double y, double z,
            String badge, String title, String detail
    ) {}

    public record EraMonumentDto(
            String monumentCode, String eraCode, String eraName, String periodSpan,
            int sortOrder, int subOrder, String buildingType,
            String monumentName, String locationLabel, String scaleSpec,
            String glbUrl, List<Double> bbox, String tagline,
            String archEssence, String materialsStruct,
            String roofBadge, String dougongBadge, String courtyardBadge,
            String deconstructCode, List<MonumentHotspotDto> hotspots
    ) {}

    public record VernacularRegionDto(
            String regionCode, String name, String subtitle, String province,
            double latitude, double longitude, double winterNoonSolarDeg, double summerNoonSolarDeg,
            int annualRainfallMm, double summerWinterDeltaC, double courtyardDhRatio, double roofSlopeDeg,
            int wallThicknessCm, double thermalInertiaIndex, double eaveOverhangM,
            String structureType, String wallMaterial, String physicsMode, boolean isJiangxiFeatured,
            int sortOrder, String accentHex, String linkedArtifactCode, String climateWisdom,
            String jiangxiCulturalLink
    ) {}

    public record KeyMetricDto(String label, String value) {}

    public record AtlasLandmarkDto(
            String landmarkCode, String scope, int sortOrder,
            String name, String schoolBadge, String provinceOrCity, String locationDetail,
            String climateZone, double lat, double lng,
            double winterNoonSolarDeg, double summerNoonSolarDeg,
            boolean isJiangxi, String accentHex, String glbUrl, String physicsMode,
            String painPoint, String architecturalSolution, String culturalStory,
            List<KeyMetricDto> keyMetrics, String deconstructCode
    ) {}

    // --- Module 2: Artifacts & Mortise ---
    public record MortisePartDto(String id, String name, int order, List<Double> delta, String desc) {}
    public record ArtifactDto(
            Long id, String code, String name, String category, String era, String school,
            String glbUrl, List<Double> bbox, boolean mountableWall, boolean puzzleLocked,
            boolean unlocked, String summary, String craftDetail, String ttsMonologue,
            List<MortisePartDto> mortiseParts, List<String> tags, int useCount
    ) {}

    // --- Module 3 & 4: Islands & Archipelago ---
    public record IslandDto(
            Long id, Long userId, String authorName, String title, String subtitle,
            String mode, String paletteCode, String solarTerm, double solarHour,
            double areaSqm, Long forkedFromId, IslandSceneJson scene, String storyNote,
            String auditStatus, int likeCount, int forkCount, String createdAt
    ) {}

    public record SaveIslandRequest(
            Long id, String title, String subtitle, String mode, String paletteCode,
            String solarTerm, Double solarHour, Double areaSqm, IslandSceneJson scene,
            String storyNote, Boolean publish, Long forkedFromId
    ) {}

    public record ForkIslandRequest(List<List<Double>> targetWalls, List<OpeningSpec> targetOpenings) {}
    public record ForkIslandResponse(IslandSceneJson forkedScene, String sourceTitle, int forkCount) {}

    public record Gen3dRequest(String prompt, String styleTag) {}
    public record Gen3dResponse(String taskId, String status, int progress, String providerMode, ArtifactDto artifact) {}

    // --- Module 4 (AI Core): Mentor RAG & Spatial Inspection ---
    public record InspectRequest(IslandSceneJson scene, String question) {}
    public record AskRequest(String question, IslandSceneJson scene) {}

    public record DefectDto(String code, String severity, String title, String detail) {}
    public record CitationDto(String bookTitle, String authorDynasty, String sectionTitle, String classicalText, String vernacularNote, double rrfScore) {}
    public record KgNodeDto(String id, String name, String type, String era, String desc) {}
    public record KgEdgeDto(String source, String target, String label) {}
    public record KgSubgraphDto(List<KgNodeDto> nodes, List<KgEdgeDto> edges) {}
    public record ScenePatchDto(String actionType, String uid, String code, String label, double targetX, double targetZ, double targetRotY) {}

    public record MentorInspectResponse(
            int score, String providerMode, String sceneSummary, String mentorCommentary,
            List<DefectDto> defects, List<CitationDto> citations, KgSubgraphDto kgGraph,
            List<ScenePatchDto> patches
    ) {}

    public record MentorAskResponse(
            String answer, String providerMode, List<CitationDto> citations, KgSubgraphDto kgGraph
    ) {}

    // --- Module 5: Insights & Admin ---
    public record RegionalStatDto(String regionName, String province, double lng, double lat, String schoolName, int heritageCount, String representativeCraft, String featureDesc) {}
    public record PaletteRankDto(String code, String name, String hex, int count) {}
    public record TopArtifactDto(String code, String name, String era, String school, int count) {}
    public record DashboardResponse(
            Map<String, Object> totals,
            List<RegionalStatDto> regionalSchools,
            List<PaletteRankDto> paletteRanks,
            List<TopArtifactDto> topArtifacts,
            KgSubgraphDto kgOverview,
            List<EraTectonicDto> eraTectonics,
            List<VernacularRegionDto> vernacularRegions
    ) {}
    public record AuditRequest(String auditStatus) {}
}
