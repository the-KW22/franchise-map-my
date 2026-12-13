package my.franchisemap.api;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.HandlerInterceptor;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

/** CORS for the site's origins only, and Cache-Control on successful read responses. */
@Configuration
class WebConfig implements WebMvcConfigurer {

	/** Seconds a CDN or browser may reuse a response. Data changes weekly, so brands live longest. */
	private static final Map<String, Integer> MAX_AGE = Map.of("/brands", 300, "/areas", 300, "/outlets", 60, "/meta", 60);

	private final String[] origins;

	WebConfig(@Value("${app.cors.allowed-origins:http://localhost:3000}") String[] origins) {
		this.origins = origins;
	}

	@Override
	public void addCorsMappings(CorsRegistry registry) {
		registry.addMapping("/**").allowedOrigins(origins).allowedMethods("GET", "HEAD", "OPTIONS");
	}

	@Override
	public void addInterceptors(InterceptorRegistry registry) {
		registry.addInterceptor(new HandlerInterceptor() {
			@Override
			public void postHandle(HttpServletRequest req, HttpServletResponse res, Object handler,
					org.springframework.web.servlet.ModelAndView mv) {
				String path = req.getRequestURI();
				int age = MAX_AGE.entrySet().stream().filter(e -> path.startsWith(e.getKey()))
						.mapToInt(Map.Entry::getValue).findFirst().orElse(0);
				if (age > 0 && res.getStatus() == 200) {
					res.setHeader("Cache-Control", "public, max-age=" + age);
				}
			}
		}).addPathPatterns("/brands/**", "/brands", "/areas/**", "/areas", "/outlets/**", "/outlets", "/meta");
	}
}
