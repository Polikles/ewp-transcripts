using System.IO;

namespace EwP.Desktop;

static class NativeFilterProtocolTests
{
    internal static void Check()
    {
        const string valid = "{\"status\":\"configured\",\"desired\":true,\"configured\":true}";
        string frame = "EWP_FILTER_RESULT:" + valid + "\n";
        if (!NativeFilterController.ParseResult("OS module information\n" + frame, 0).Success)
            throw new InvalidDataException("Framed configuration result rejected");
        const string partial = "EWP_FILTER_RESULT:{\"status\":\"policy-check-required\",\"desired\":true,\"configured\":false,\"managed\":true,\"stage\":\"policy-inventory\",\"code\":-2147024891}";
        var permission = NativeFilterController.ParseResult(partial, 0);
        if (permission.status != "policy-check-required" || permission.Success || permission.configured)
            throw new InvalidDataException("Partial policy read treated as complete verification");
        foreach (string invalid in new[] { partial.Replace("-2147024891", "0"), partial.Replace("\"managed\":true", "\"managed\":false"), partial.Replace("\"desired\":true", "\"desired\":false") })
            if (NativeFilterController.ParseResult(invalid, 0).status == "policy-check-required")
                throw new InvalidDataException("Unbound permission state accepted");
        foreach (var sample in new[] {
            (valid, 0), (frame + frame, 0), (frame, 2),
            ("EWP_FILTER_RESULT:{\"status\":\"disabled\",\"desired\":true}", 0),
            ("EWP_FILTER_RESULT:{\"status\":\"configured\",\"configured\":false}", 0),
            ("EWP_FILTER_RESULT:{\"status\":\"configured\",\"configured\":\"true\"}", 0),
            ("EWP_FILTER_RESULT:{broken", 0), (new string('x', 8193) + frame, 0) })
            if (NativeFilterController.ParseResult(sample.Item1, sample.Item2).Success)
                throw new InvalidDataException("Unconfirmed result accepted");
    }
}
