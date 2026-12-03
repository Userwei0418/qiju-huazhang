package com.qiju.controller;

import com.qiju.common.ApiResponse;
import com.qiju.common.RbacAspect;
import com.qiju.common.RequireRole;
import com.qiju.common.UserSession;
import com.qiju.model.QijuModels.*;
import com.qiju.service.ClassicalHybridRetriever;
import com.qiju.service.CulturalPlatformService;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;

@RestController
@RequestMapping("/api")
public class QijuApiController {

    private final CulturalPlatformService platformService;
    private final ClassicalHybridRetriever ragRetriever;
    private final RbacAspect rbacAspect;

    public QijuApiController(
            CulturalPlatformService platformService,
            ClassicalHybridRetriever ragRetriever,
            RbacAspect rbacAspect) {
        this.platformService = platformService;
        this.ragRetriever = ragRetriever;
        this.rbacAspect = rbacAspect;
    }

    @GetMapping("/health")
    public ApiResponse<Map<String, Object>> health() {
        return ApiResponse.ok(Map.of("service", "qiju-huazhang-backend", "status", "UP"));
    }

    // --- 1. Auth ---
    @PostMapping("/auth/login")
    public ApiResponse<LoginResponse> login(@RequestBody(required = false) LoginRequest req) {
        return ApiResponse.ok(platformService.login(req));
    }

    @GetMapping("/auth/me")
    public ApiResponse<UserInfoDto> me() {
        UserSession session = rbacAspect.resolveCurrentUser();
        return ApiResponse.ok(platformService.getUserInfo(session));
    }

    // --- 2. Chronicle (千秋筑脉) ---
    @GetMapping("/chronicle/eras")
    public ApiResponse<List<EraChronicleDto>> listEras() {
        return ApiResponse.ok(platformService.listChronicleEras());
    }

    @GetMapping("/chronicle/tectonics")
    public ApiResponse<List<EraTectonicDto>> listEraTectonics() {
        return ApiResponse.ok(platformService.listEraTectonics());
    }

    @GetMapping("/chronicle/monuments")
    public ApiResponse<List<EraMonumentDto>> listEraMonuments(@RequestParam(required = false) String era) {
        return ApiResponse.ok(platformService.listEraMonuments(era));
    }

    @GetMapping("/chronicle/vernacular-regions")
    public ApiResponse<List<VernacularRegionDto>> listVernacularRegions() {
        return ApiResponse.ok(platformService.listVernacularRegions());
    }

    @GetMapping("/atlas/landmarks")
    public ApiResponse<List<AtlasLandmarkDto>> listAtlasLandmarks(@RequestParam(required = false) String scope) {
        return ApiResponse.ok(platformService.listAtlasLandmarks(scope));
    }

    // --- 3. Artifacts & Mortise (格物解构) ---
    @GetMapping("/artifacts")
    public ApiResponse<List<ArtifactDto>> listArtifacts(
            @RequestParam(required = false) String category,
            @RequestParam(required = false) String era,
            @RequestParam(required = false) String keyword) {
        UserSession user = rbacAspect.resolveCurrentUser();
        return ApiResponse.ok(platformService.listArtifacts(category, era, keyword, user.id()));
    }

    @PostMapping("/artifacts/{code}/unlock")
    public ApiResponse<Map<String, Object>> unlockArtifact(@PathVariable String code) {
        UserSession user = rbacAspect.resolveCurrentUser();
        return ApiResponse.ok(platformService.unlockArtifact(code, user));
    }

    // --- 4. DIY Islands & Community Archipelago (方寸筑屿 & 万家雅集) ---
    @GetMapping("/islands")
    public ApiResponse<List<IslandDto>> listIslands(@RequestParam(required = false) String status) {
        return ApiResponse.ok(platformService.listIslands(status));
    }

    @GetMapping("/islands/{id}")
    public ApiResponse<IslandDto> getIsland(@PathVariable Long id) {
        return ApiResponse.ok(platformService.getIsland(id));
    }

    @PostMapping("/islands")
    public ApiResponse<IslandDto> saveIsland(@RequestBody SaveIslandRequest req) {
        UserSession user = rbacAspect.resolveCurrentUser();
        return ApiResponse.ok(platformService.saveIsland(req, user));
    }

    @PostMapping("/islands/{id}/like")
    public ApiResponse<Map<String, Object>> likeIsland(@PathVariable Long id) {
        return ApiResponse.ok(platformService.likeIsland(id));
    }

    @PostMapping("/islands/{id}/fork")
    public ApiResponse<ForkIslandResponse> forkIsland(
            @PathVariable Long id,
            @RequestBody(required = false) ForkIslandRequest req) {
        return ApiResponse.ok(platformService.forkIslandIntoFloorplan(id, req));
    }

    @PostMapping("/islands/gen3d")
    public ApiResponse<Gen3dResponse> generate3d(@RequestBody Gen3dRequest req) {
        UserSession user = rbacAspect.resolveCurrentUser();
        return ApiResponse.ok(platformService.generate3dCraft(req, user));
    }

    // --- 5. Scene-Aware Classical RAG Mentor (营造司南) ---
    @PostMapping("/mentor/inspect")
    public ApiResponse<MentorInspectResponse> inspectScene(@RequestBody InspectRequest req) {
        platformService.recordMentorInspectionTelemetry();
        return ApiResponse.ok(ragRetriever.inspectScene(req != null ? req.scene() : null, req != null ? req.question() : null));
    }

    @PostMapping(value = "/mentor/inspect/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public SseEmitter inspectSceneStream(@RequestBody InspectRequest req) {
        SseEmitter emitter = new SseEmitter(60_000L);
        CompletableFuture.runAsync(() -> {
            try {
                platformService.recordMentorInspectionTelemetry();
                emitter.send(SseEmitter.event().name("stage").data("正在解析 3D 场景拓扑与门窗受光角..."));
                MentorInspectResponse res = ragRetriever.inspectScene(
                        req != null ? req.scene() : null,
                        req != null ? req.question() : null);
                emitter.send(SseEmitter.event().name("result").data(res));
                emitter.complete();
            } catch (Exception ex) {
                emitter.completeWithError(ex);
            }
        });
        return emitter;
    }

    @PostMapping("/mentor/ask")
    public ApiResponse<MentorAskResponse> askMentor(@RequestBody AskRequest req) {
        return ApiResponse.ok(ragRetriever.askQuestion(
                req != null ? req.question() : null,
                req != null ? req.scene() : null));
    }

    // --- 6. Insights Dashboard & RBAC Admin Hub (器脉万象 & 中枢管理) ---
    @GetMapping("/insights/dashboard")
    public ApiResponse<DashboardResponse> getDashboard() {
        return ApiResponse.ok(platformService.getInsightsDashboard());
    }

    @GetMapping("/admin/islands")
    public ApiResponse<List<IslandDto>> adminListIslands() {
        return ApiResponse.ok(platformService.listIslands("ALL"));
    }

    @PostMapping("/admin/islands/{id}/audit")
    @RequireRole({"ADMIN", "USER"})
    public ApiResponse<IslandDto> auditIsland(@PathVariable Long id, @RequestBody AuditRequest req) {
        return ApiResponse.ok(platformService.auditIsland(id, req != null ? req.auditStatus() : "PUBLISHED"));
    }

    @PostMapping("/admin/cache/evict")
    @RequireRole({"ADMIN", "USER"})
    public ApiResponse<Map<String, Object>> evictCache() {
        return ApiResponse.ok(platformService.evictAllCaches());
    }
}
