using UnityEngine;

namespace EnterpriseEdition.Carpets
{
    internal static class CarpetPatternArt
    {
        internal const int RowCount = 4;

        internal static Color32[] DrawRows(int tileWidth, int tileHeight)
        {
            const int shapes = 4;
            int width = tileWidth * shapes;
            int rowSize = width * tileHeight;
            var pixels = new Color32[rowSize * RowCount];
            for (int row = 0; row < tileHeight; row++)
            {
                float y = (row + .5f) / tileHeight;
                int heatherRow = (tileHeight - 1 - row) * width;
                int decoRow = heatherRow + rowSize;
                int graphiteRow = decoRow + rowSize;
                int woolRow = graphiteRow + rowSize;
                for (int column = 0; column < tileWidth; column++)
                {
                    float x = (column + .5f) / tileWidth;
                    int weave = WovenGrain(x, y);
                    var deco = DecoFan(x, y, weave);
                    var heather = HeatheredWool(x, y);
                    for (int shape = 0; shape < shapes; shape++)
                    {
                        float distance = DistanceToEdge(shape, x, y);
                        byte alpha = shape == 0 ? (byte)255 :
                            (byte)Mathf.RoundToInt(255 * Mathf.Clamp01(.5f + distance * tileHeight));
                        int index = shape * tileWidth + column;
                        pixels[woolRow + index] = DoubleBorder(distance, weave, alpha);
                        pixels[graphiteRow + index] = Pinstripe(x, weave, alpha);
                        deco.a = alpha;
                        heather.a = alpha;
                        pixels[decoRow + index] = deco;
                        pixels[heatherRow + index] = heather;
                    }
                }
            }
            return pixels;
        }

        internal static Texture2D DrawWovenNormals()
        {
            const int tile = 256;
            const int width = tile * 4;
            const float turn = 2 * Mathf.PI;
            var pixels = new Color32[width * tile];
            for (int row = 0; row < tile; row++)
            {
                float y = (row + .5f) / tile;
                for (int column = 0; column < tile; column++)
                {
                    float x = (column + .5f) / tile;
                    float warp = Mathf.Sin(turn * x * 78) * (.65f + .35f * Mathf.Cos(turn * y * 59));
                    float weft = Mathf.Sin(turn * y * 59) * (.65f + .35f * Mathf.Cos(turn * x * 78));
                    // The vanilla normal shader reads packed X from alpha and Y from green.
                    var normal = new Color32(255, (byte)Mathf.RoundToInt(128 + weft * 15), 255,
                        (byte)Mathf.RoundToInt(128 + warp * 18));
                    for (int shape = 0; shape < 4; shape++)
                        pixels[row * width + shape * tile + column] = normal;
                }
            }
            var texture = new Texture2D(width, tile, TextureFormat.RGBA32, true, true)
            {
                name = "EE Woven Carpet Normals",
                wrapMode = TextureWrapMode.Repeat,
                filterMode = FilterMode.Trilinear,
                anisoLevel = 4
            };
            texture.SetPixels32(pixels);
            texture.Apply(true, true);
            return texture;
        }

        private static float DistanceToEdge(int shape, float x, float y)
        {
            switch (shape)
            {
                // The square piece supplies a straight edge between corner tiles.
                case 0: return y;
                case 1: return 1 - new Vector2(1 - x, 1 - y).magnitude;
                case 2: return new Vector2(x, 1 - y).magnitude - 1;
                default: return (y - x) * .7071068f;
            }
        }

        private static int WovenGrain(float x, float y)
        {
            // Whole-number frequencies keep the grain periodic across seams.
            const float turn = 2 * Mathf.PI;
            float yarn = Mathf.Cos(turn * x * 101) * Mathf.Cos(turn * y * 88);
            float variation = Mathf.Sin(turn * (x * 17 + y * 13)) * Mathf.Sin(turn * (x * 31 - y * 29));
            return Mathf.RoundToInt(12 + 8 * yarn + 4 * variation);
        }

        private static Color32 DoubleBorder(float distance, int weave, byte alpha)
        {
            bool border = (distance >= .068f && distance < .114f) || (distance >= .155f && distance < .181f);
            return border
                ? new Color32(0, (byte)(249 - weave), (byte)(6 + weave), alpha)
                : new Color32((byte)(248 - weave), 0, (byte)(7 + weave), alpha);
        }

        private static Color32 Pinstripe(float x, int weave, byte alpha)
        {
            float distance = Mathf.Abs(Mathf.Repeat(x * 3 + .5f, 1) - .5f) / 3;
            bool stripe = distance >= .008f && distance < .018f;
            return stripe
                ? new Color32(0, (byte)(244 - weave), (byte)(11 + weave), alpha)
                : new Color32((byte)(249 - weave), 0, (byte)(6 + weave), alpha);
        }

        private static Color32 DecoFan(float x, float y, int weave)
        {
            const float rowHeight = .25f;
            int row = Mathf.FloorToInt(y / rowHeight);
            float stagger = (row % 2) * .25f;
            float dx = (Mathf.Repeat(x + stagger, .5f) - .25f) / .246f;
            float dy = (.234f - (y - row * rowHeight)) / .214f;
            float radius = new Vector2(dx, dy).magnitude;
            float angle = Mathf.Abs(Mathf.Atan2(dx, dy));
            const float spread = 1.19f;
            float inside = Mathf.Clamp01((1.015f - radius) / .018f) *
                Mathf.Clamp01((spread - angle) * radius / .02f);
            float lip = ThreadLine(radius - .969f, .016f);
            float innerRim = ThreadLine(radius - .819f, .014f);
            float flare = Mathf.Abs(Mathf.Repeat(angle + .145f, .29f) - .145f);
            float ribs = ThreadLine(flare * radius, .014f) *
                Mathf.Clamp01((.81f - radius) / .035f) * Mathf.Clamp01((radius - .13f) / .035f);
            float rimSides = ThreadLine((spread - .033f - angle) * radius, .015f) *
                Mathf.Clamp01((radius - .20f) / .035f);
            float heel = ThreadLine(radius - .166f, .019f);
            int cream = Mathf.RoundToInt(inside * Mathf.Max(Mathf.Max(lip, innerRim),
                Mathf.Max(heel, Mathf.Max(ribs, rimSides))) * (228 - weave));
            int moss = Mathf.RoundToInt((weave + 105 * inside) * (1 - cream / 255f));
            return new Color32((byte)(255 - cream - moss), (byte)cream, (byte)moss, 255);
        }

        private static float ThreadLine(float distance, float halfWidth)
        {
            return Mathf.Clamp01((halfWidth + .009f - Mathf.Abs(distance)) / .018f);
        }

        private static Color32 HeatheredWool(float x, float y)
        {
            // Fold the sample so the yarn colors meet even on quarter-turned corners.
            float u = Mathf.Min(x, 1 - x);
            float v = Mathf.Min(y, 1 - y);
            float across = Mathf.Min(u, v);
            float along = Mathf.Max(u, v);
            float fleece = .75f * FiberNoise(across, along, 64) + .25f * FiberNoise(across, along, 23);
            int dark = Mathf.RoundToInt(Mathf.Clamp01((.54f - fleece) * 2.7f) * 202);
            int light = Mathf.RoundToInt(Mathf.Clamp01((fleece - .50f) * 2.5f) * 211);
            return new Color32((byte)(255 - dark - light), (byte)dark, (byte)light, 255);
        }

        private static float FiberNoise(float x, float y, int period)
        {
            float column = x * period;
            float row = y * period;
            int i = Mathf.FloorToInt(column);
            int j = Mathf.FloorToInt(row);
            int right = (i + 1) % period;
            int bottom = (j + 1) % period;
            float dx = column - i;
            float dy = row - j;
            return Mathf.Lerp(Mathf.Lerp(FiberSample(i, j), FiberSample(right, j), dx),
                Mathf.Lerp(FiberSample(i, bottom), FiberSample(right, bottom), dx), dy);
        }

        private static float FiberSample(int x, int y)
        {
            uint hash = (uint)(x * 374761393L + y * 668265263L + 17);
            hash = (hash ^ (hash >> 13)) * 1274126177u;
            return ((hash ^ (hash >> 16)) & 255u) / 255f;
        }
    }
}
