"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.ProjectSchema = void 0;
const zod_1 = require("zod");
exports.ProjectSchema = zod_1.z.object({
    id: zod_1.z.number(),
    slug: zod_1.z.string(),
    title: zod_1.z.string(),
    subtitle: zod_1.z.string().optional(),
    type: zod_1.z.string(),
    category: zod_1.z.string(),
    tags: zod_1.z.array(zod_1.z.string()).optional(),
    cover_image: zod_1.z.string().optional(),
    created_at: zod_1.z.string(),
    updated_at: zod_1.z.string(),
    sections: zod_1.z.array(zod_1.z.object({
        'id': zod_1.z.number(),
        'type': zod_1.z.string(),
        'title': zod_1.z.string().optional(),
        'paragraphs': zod_1.z.array(zod_1.z.union([zod_1.z.string(), zod_1.z.object({ type: zod_1.z.literal('image'), src: zod_1.z.string() })])),
        'media': zod_1.z.array(zod_1.z.string()).optional(),
        'cta': zod_1.z.object({
            'label': zod_1.z.string(),
            'link': zod_1.z.string()
        }).optional()
    })),
});
