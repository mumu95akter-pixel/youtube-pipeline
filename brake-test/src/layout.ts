import {CONFIG} from './config';

export const N = CONFIG.trucks.length;
export const LANE_W = 5.2; // m
export const TS = 1.5; // visual scale of the truck models (they're drawn "toy-size" so they read in a vertical frame)
export const TRUCK_LEN = 10.4 * TS; // bumper to tail
export const REAR_AXLE = 8.0 * TS; // bumper to rear axle
export const TRUCK_H = 4.0 * TS;
export const ROAD_HALF = (N * LANE_W) / 2 + 1.4;
export const ROAD_NEAR_Z = 140; // road starts behind the camera
export const ROAD_FAR_Z = -560;

export const laneX = (i: number) => (i - (N - 1) / 2) * LANE_W;
export const SPREAD = Math.max(1, N / 3); // widens the camera framing for more lanes
