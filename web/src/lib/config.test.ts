import { describe, expect, it } from "vitest";
import { API_BASE_URL, CLUSTER_MAX_ZOOM, MAP_STYLE_URL } from "./config";

describe("config", () => {
  it("defaultsToLocalhostApi", () => {
    expect(API_BASE_URL).toBe("http://localhost:8080");
  });
  it("usesPositronAndClusterSwitchZoom12", () => {
    expect(MAP_STYLE_URL).toBe("https://tiles.openfreemap.org/styles/positron");
    expect(CLUSTER_MAX_ZOOM).toBe(12);
  });
});
