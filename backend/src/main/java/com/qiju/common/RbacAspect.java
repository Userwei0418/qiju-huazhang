package com.qiju.common;

import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.Around;
import org.aspectj.lang.annotation.Aspect;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

import java.util.Arrays;

@Aspect
@Component
public class RbacAspect {
    private final StringRedisTemplate redis;
    private final ObjectMapper mapper;

    public RbacAspect(StringRedisTemplate redis, ObjectMapper mapper) {
        this.redis = redis;
        this.mapper = mapper;
    }

    public UserSession resolveCurrentUser() {
        ServletRequestAttributes attrs = (ServletRequestAttributes) RequestContextHolder.getRequestAttributes();
        if (attrs == null) {
            return UserSession.defaultScholar();
        }
        HttpServletRequest req = attrs.getRequest();
        String auth = req.getHeader("Authorization");
        if (auth != null && auth.startsWith("Bearer ")) {
            String token = auth.substring(7).trim();
            if ("demo-admin-token".equals(token)) {
                return new UserSession(1L, "admin", "司南掌院", "ADMIN", "QIJU0001");
            }
            if ("demo-user-token".equals(token)) {
                return UserSession.defaultScholar();
            }
            try {
                String json = redis.opsForValue().get("qiju:session:" + token);
                if (json != null && !json.isBlank()) {
                    return mapper.readValue(json, UserSession.class);
                }
            } catch (Exception ignored) {
            }
        }
        return UserSession.defaultScholar();
    }

    @Around("@annotation(requireRole)")
    public Object checkRole(ProceedingJoinPoint pjp, RequireRole requireRole) throws Throwable {
        UserSession user = resolveCurrentUser();
        boolean allowed = Arrays.asList(requireRole.value()).contains(user.role());
        if (!allowed) {
            throw new BusinessException(403, "权限不足：需要角色 " + Arrays.toString(requireRole.value()));
        }
        return pjp.proceed();
    }
}
